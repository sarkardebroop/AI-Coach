# Read requirements.txt and check installed versions of each package
Write-Host "Checking versions of packages in requirements.txt..."

# Get package names (strip comments and version specifiers)
$packages = Get-Content .\requirements.txt | ForEach-Object {
    $_.Trim() -replace "([<>=!~].*)",""  # remove version specifiers
} | Where-Object { $_ -and ($_ -notmatch "^\s*#") }

foreach ($pkg in $packages) {
    try {
        $info = pip show $pkg 2>$null
        if ($info) {
            $version = ($info | Where-Object { $_ -like "Version:*" }) -replace "Version:\s*", ""
            Write-Host "$pkg : $version"
        } else {
            Write-Host "$pkg : NOT INSTALLED" -ForegroundColor Red
        }
    } catch {
        Write-Host "$pkg : ERROR CHECKING" -ForegroundColor Yellow
    }
}
