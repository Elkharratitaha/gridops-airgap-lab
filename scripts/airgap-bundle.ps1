param(
    [string]$Version = "1.0.2"
)

New-Item -ItemType Directory -Force -Path "./offline-bundle" | Out-Null

Write-Host "[1/2] Export de l'image Docker en archive .tar..."
docker save localhost:8082/gridops-service:$Version -o "./offline-bundle/gridops-service-$Version.tar"

Write-Host "[2/2] Packaging du Chart Helm en .tgz..."
helm package ./charts/gridops-service --version $Version --app-version $Version -d ./offline-bundle

Write-Host "Bundle Air-Gapped pret dans ./offline-bundle/ !"