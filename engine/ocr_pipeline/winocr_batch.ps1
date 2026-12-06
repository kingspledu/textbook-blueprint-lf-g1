param(
    [int]$StartPage = 1,
    [int]$EndPage = 270,
    [string]$ImgDir = "C:\Users\고보민\Downloads\antigravity\foundation\textbook-blueprint\assets\original_pages",
    [string]$OutDir = "C:\Users\고보민\Downloads\antigravity\foundation\textbook-blueprint\validation\ocr_reports\raw_winocr"
)

Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Storage.StorageFile, Windows.Storage, ContentType=WindowsRuntime]
$null = [Windows.Graphics.Imaging.BitmapDecoder, Windows.Graphics.Imaging, ContentType=WindowsRuntime]
$null = [Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType=WindowsRuntime]

$asTaskGeneric = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
    $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'
})[0]

function Await-WinRT($AsyncOp, $ResultType) {
    $netTask = $asTaskGeneric.MakeGenericMethod($ResultType).Invoke($null, @($AsyncOp))
    $netTask.Wait(-1) | Out-Null
    return $netTask.Result
}

New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$ocrEngine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()
if ($null -eq $ocrEngine) {
    $lang = [Windows.Globalization.Language]::new("ko")
    $ocrEngine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage($lang)
}

$processed = 0
$sw = [System.Diagnostics.Stopwatch]::StartNew()

for ($p = $StartPage; $p -le $EndPage; $p++) {
    $pStr = $p.ToString("000")
    $imgPath = Join-Path $ImgDir "pdf_$pStr.jpeg"
    $outPath = Join-Path $OutDir "ocr_$pStr.json"
    if (-not (Test-Path $imgPath)) { continue }

    $file = Await-WinRT ([Windows.Storage.StorageFile]::GetFileFromPathAsync($imgPath)) ([Windows.Storage.StorageFile])
    $stream = Await-WinRT ($file.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
    $decoder = Await-WinRT ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
    $bitmap = Await-WinRT ($decoder.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
    $result = Await-WinRT ($ocrEngine.RecognizeAsync($bitmap)) ([Windows.Media.Ocr.OcrResult])

    $lines = @()
    foreach ($line in $result.Lines) {
        $words = @()
        $minX = 999999; $minY = 999999; $maxX = 0; $maxY = 0
        foreach ($w in $line.Words) {
            $r = $w.BoundingRect
            if ($r.X -lt $minX) { $minX = $r.X }
            if ($r.Y -lt $minY) { $minY = $r.Y }
            if (($r.X + $r.Width) -gt $maxX) { $maxX = $r.X + $r.Width }
            if (($r.Y + $r.Height) -gt $maxY) { $maxY = $r.Y + $r.Height }
            $words += [ordered]@{
                text = $w.Text
                x = [math]::Round($r.X, 1)
                y = [math]::Round($r.Y, 1)
                width = [math]::Round($r.Width, 1)
                height = [math]::Round($r.Height, 1)
            }
        }
        $lines += [ordered]@{
            text = $line.Text
            bbox_px = [ordered]@{
                x = [math]::Round($minX, 1)
                y = [math]::Round($minY, 1)
                width = [math]::Round($maxX - $minX, 1)
                height = [math]::Round($maxY - $minY, 1)
            }
            words = $words
        }
    }

    $payload = [ordered]@{
        physical_pdf_page = $p
        page_id = "LF_G1_PDF_$pStr"
        ocr_engine = "Windows.Media.Ocr"
        language = $ocrEngine.RecognizerLanguage.LanguageTag
        line_count = $lines.Count
        full_text = $result.Text
        lines = $lines
    }
    $payload | ConvertTo-Json -Depth 6 | Set-Content -Path $outPath -Encoding UTF8
    $stream.Dispose()
    $bitmap.Dispose()
    $processed++
}

$sw.Stop()
Write-Output ("OCR_DONE processed=$processed elapsed_sec=" + [math]::Round($sw.Elapsed.TotalSeconds, 2))
