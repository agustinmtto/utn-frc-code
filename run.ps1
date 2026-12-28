$ErrorActionPreference = 'Stop'

Push-Location $PSScriptRoot
try {
    if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
        throw 'uv no esta instalado o no esta disponible en PATH.'
    }
    if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
        throw 'Docker no esta instalado o no esta disponible en PATH.'
    }
    Write-Host 'Comprobando Docker Desktop...'
    docker info --format '{{.ServerVersion}}'
    if ($LASTEXITCODE -ne 0) {
        throw 'No se puede acceder al motor de Docker. Abri Docker Desktop y espera a que inicie. Ejecuta este script desde una terminal normal de Windows.'
    }

    if (-not (Test-Path -LiteralPath '.env' -PathType Leaf)) {
        throw 'Falta .env. Copia .env.example y configura OPENAI_API_KEY.'
    }

    $env:UV_CACHE_DIR = Join-Path $PSScriptRoot '.uv-cache'
    Write-Host 'Instalando dependencias si faltan y ejecutando la Crew...'
    uv run --locked --system-certs --python 3.13 --no-managed-python coder
    if ($LASTEXITCODE -ne 0) {
        throw 'uv o la Crew finalizaron con un error. Revisa el mensaje anterior.'
    }
}
finally {
    Pop-Location
}
