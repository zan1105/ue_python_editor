param(
    [string]$OutputDir = "",
    [string[]]$Symbols = @()
)

$ErrorActionPreference = "Stop"

$scriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$frameworkRoot = Resolve-Path (Join-Path $scriptRoot "..")

if ([string]::IsNullOrWhiteSpace($OutputDir)) {
    $OutputDir = Join-Path $frameworkRoot "references\\ue_python_api"
}

$outputPath = [System.IO.Path]::GetFullPath($OutputDir)
$null = New-Item -ItemType Directory -Force -Path $outputPath

$sourceUrl = "https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/"
$indexPath = Join-Path $outputPath "index.html"
$metadataPath = Join-Path $outputPath "snapshot.json"
$symbolIndexPath = Join-Path $outputPath "symbol_index.json"

Invoke-WebRequest -Uri $sourceUrl -OutFile $indexPath

$indexHtml = Get-Content -Raw -Path $indexPath
$symbolPattern = '<a[^>]+href="(?<href>[^"]+)"[^>]*>\s*<code[^>]*>.*?<span class="pre">unreal\.(?<symbol>[^<]+)</span>'
$regexOptions = [System.Text.RegularExpressions.RegexOptions]::IgnoreCase -bor [System.Text.RegularExpressions.RegexOptions]::Singleline
$matches = [System.Text.RegularExpressions.Regex]::Matches($indexHtml, $symbolPattern, $regexOptions)

$symbolRows = New-Object System.Collections.Generic.List[object]
$symbolLookup = @{}

foreach ($match in $matches) {
    $symbolName = $match.Groups["symbol"].Value.Trim()
    $href = $match.Groups["href"].Value.Trim()
    if ([string]::IsNullOrWhiteSpace($symbolName) -or [string]::IsNullOrWhiteSpace($href)) {
        continue
    }
    if ($symbolLookup.ContainsKey($symbolName)) {
        continue
    }

    $relativePath = ($href -split '\?')[0]
    $localFile = Join-Path $outputPath ($relativePath -replace '/', '\')
    $row = [ordered]@{
        symbol = $symbolName
        href = $href
        relative_path = $relativePath
        local_file = $relativePath
        local_exists = Test-Path $localFile
    }
    $symbolLookup[$symbolName] = $row
    $symbolRows.Add($row)
}

$downloadedSymbols = @()
if ($Symbols.Count -gt 0) {
    foreach ($symbol in $Symbols) {
        $trimmed = $symbol.Trim()
        if ([string]::IsNullOrWhiteSpace($trimmed)) {
            continue
        }
        if (-not $symbolLookup.ContainsKey($trimmed)) {
            throw "Requested symbol not found in local index: $trimmed"
        }

        $row = $symbolLookup[$trimmed]
        $localFile = $row.local_file
        $localDir = Split-Path -Parent $localFile
        if (-not (Test-Path $localDir)) {
            $null = New-Item -ItemType Directory -Force -Path $localDir
        }

        $pageUri = [System.Uri]::new([System.Uri]$sourceUrl, $row.href)
        Invoke-WebRequest -Uri $pageUri.AbsoluteUri -OutFile $localFile

        $row.local_exists = Test-Path $localFile
        $downloadedSymbols += $trimmed
    }
}

$symbolRows | ConvertTo-Json -Depth 4 | Set-Content -Path $symbolIndexPath -Encoding UTF8

$metadata = [ordered]@{
    source_url = $sourceUrl
    fetched_at_utc = (Get-Date).ToUniversalTime().ToString("o")
    output_dir = "."
    index_file = "index.html"
    symbol_index_file = "symbol_index.json"
    downloaded_symbols = $downloadedSymbols
}

$metadata | ConvertTo-Json -Depth 4 | Set-Content -Path $metadataPath -Encoding UTF8

Write-Output ("Saved Unreal Python API snapshot to: {0}" -f $indexPath)
Write-Output ("Saved snapshot metadata to: {0}" -f $metadataPath)
Write-Output ("Saved symbol index to: {0}" -f $symbolIndexPath)
if ($downloadedSymbols.Count -gt 0) {
    Write-Output ("Downloaded symbol pages: {0}" -f ($downloadedSymbols -join ", "))
}
