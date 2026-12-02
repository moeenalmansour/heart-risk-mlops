param([Parameter(Mandatory = $true)][string]$Username)

$root = Split-Path -Parent $PSScriptRoot
$files = @("README.md", "argocd/application.yaml", "k8s/kustomization.yaml")

foreach ($file in $files) {
    $path = Join-Path $root $file
    $text = [IO.File]::ReadAllText($path)
    $text = $text.Replace("ghcr.io/OWNER/", "ghcr.io/$($Username.ToLower())/")
    $text = $text.Replace("github.com/OWNER/", "github.com/$Username/")
    [IO.File]::WriteAllText($path, $text)
    Write-Host "updated $file"
}
