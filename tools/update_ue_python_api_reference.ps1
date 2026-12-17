param(
    [string]$OutputDir = "",
    [string[]]$Symbols = @(),
    [ValidatePattern('^\d+\.\d+$')]
    [string]$Version = "5.9"
)

$ErrorActionPreference = "Stop"

$scriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$frameworkRoot = Resolve-Path (Join-Path $scriptRoot "..")

$cacheRoot = Join-Path $frameworkRoot "references/ue_python_api"
$activate = [string]::IsNullOrWhiteSpace($OutputDir)
if ($activate) {
    $OutputDir = Join-Path $cacheRoot "versions/$Version"
}

$outputPath = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutputDir)
$null = New-Item -ItemType Directory -Force -Path $outputPath

$sourceUrl = "https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/?application_version=$Version"
$indexPath = Join-Path $outputPath "index.html"
$metadataPath = Join-Path $outputPath "snapshot.json"
$symbolIndexPath = Join-Path $outputPath "symbol_index.json"

function Get-VerifiedPythonDoc([string]$Url) {
    $page = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 45
    $title = [regex]::Match($page.Content, '<title>(.*?)</title>').Groups[1].Value
    if ($title -notmatch ("Unreal Python " + [regex]::Escape($Version) + "\b")) {
        throw "Expected Unreal Python $Version at $Url. Received '$title'."
    }
    return $page.Content
}

$indexHtml = Get-VerifiedPythonDoc $sourceUrl
$symbolPattern = '<a[^>]+href="(?<href>[^"]+)"[^>]*>\s*<code[^>]*>\s*<span class="pre">unreal\.(?<symbol>[^<]+)</span>'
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

    $relativePath = ($href -split '[?#]')[0]
    if ($relativePath -notmatch '^([a-zA-Z0-9_-]+/)*[a-zA-Z0-9_.-]+\.html$') { continue }
    # The .html URL redirects through HTTP. Request the canonical HTTPS page directly.
    $href = ($relativePath -replace '\.html$', '') + "?application_version=$Version"
    $localFile = Join-Path $outputPath $relativePath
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

if (-not $symbolLookup.ContainsKey("EditorAssetSubsystem")) { throw "Incomplete Python API index" }
$downloadedSymbols = @()
$utf8 = [System.Text.UTF8Encoding]::new($false)
if ($Symbols.Count -gt 0) {
    foreach ($symbol in ($Symbols -split ',')) {
        $trimmed = $symbol.Trim()
        if ([string]::IsNullOrWhiteSpace($trimmed)) {
            continue
        }
        if (-not $symbolLookup.ContainsKey($trimmed)) {
            throw "Requested symbol not found in local index: $trimmed"
        }

        $row = $symbolLookup[$trimmed]
        $localFile = Join-Path $outputPath $row.relative_path
        $localDir = Split-Path -Parent $localFile
        if (-not (Test-Path $localDir)) {
            $null = New-Item -ItemType Directory -Force -Path $localDir
        }

        $pageUri = [System.Uri]::new([System.Uri]$sourceUrl, $row.href)
        $html = Get-VerifiedPythonDoc $pageUri.AbsoluteUri
        [System.IO.File]::WriteAllText($localFile, $html, $utf8)

        $row.local_exists = Test-Path $localFile
        $downloadedSymbols += $trimmed
    }
}

[System.IO.File]::WriteAllText($indexPath, $indexHtml, $utf8)
$symbolRows | ConvertTo-Json -Depth 4 | Set-Content -Path $symbolIndexPath -Encoding UTF8

$metadata = [ordered]@{
    source_url = $sourceUrl
    engine_version = $Version
    symbol_count = $symbolRows.Count
    fetched_at_utc = (Get-Date).ToUniversalTime().ToString("o")
    output_dir = "."
    index_file = "index.html"
    symbol_index_file = "symbol_index.json"
    downloaded_symbols = $downloadedSymbols
}

$metadata | ConvertTo-Json -Depth 4 | Set-Content -Path $metadataPath -Encoding UTF8
if ($activate) {
    [System.IO.File]::WriteAllText((Join-Path $cacheRoot "current.txt"), $Version, $utf8)
}

Write-Output ("Saved Unreal Python API snapshot to: {0}" -f $indexPath)
Write-Output ("Saved snapshot metadata to: {0}" -f $metadataPath)
Write-Output ("Saved symbol index to: {0}" -f $symbolIndexPath)
if ($downloadedSymbols.Count -gt 0) {
    Write-Output ("Downloaded symbol pages: {0}" -f ($downloadedSymbols -join ", "))
}
