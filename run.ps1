param(
    [ValidateSet('dev','prod','test','seed','migrate','logs','clean','help')]
    [string]$Command = 'help'
)

$COMPOSE_FILES = @{}
$COMPOSE_FILES['dev'] = "-f infra/docker/docker-compose.dev.yml"
$COMPOSE_FILES['prod'] = "-f infra/docker/docker-compose.prod.yml"
$COMPOSE_FILES['test'] = "-f infra/docker/docker-compose.test.yml"

function Write-Header {
    param([string]$Text)
    Write-Host "`n========================================" -ForegroundColor Cyan
    Write-Host "  $Text" -ForegroundColor Cyan
    Write-Host "========================================" -ForegroundColor Cyan
}

function Show-Help {
    Write-Header "CareerPilot AI - Run Script"
    Write-Host "Usage: .\run.ps1 <command>`n"
    Write-Host "Commands:" -ForegroundColor Yellow
    Write-Host "  dev       Start development environment (hot-reload)"
    Write-Host "  prod      Start production environment"
    Write-Host "  test      Start test environment"
    Write-Host "  seed      Run database seed data"
    Write-Host "  migrate   Run Alembic migrations"
    Write-Host "  logs      View logs"
    Write-Host "  clean     Clean up Docker resources"
    Write-Host "  help      Show this help message`n"
    Write-Host "Examples:" -ForegroundColor Yellow
    Write-Host "  .\run.ps1 dev"
    Write-Host "  .\run.ps1 migrate"
    Write-Host "  .\run.ps1 seed"
}

# Check if Docker is running
function Test-DockerRunning {
    try {
        $null = docker info 2>&1
        return $true
    } catch {
        return $false
    }
}

# Load .env file
function Import-EnvFile {
    if (Test-Path ".env") {
        Get-Content ".env" | ForEach-Object {
            if ($_ -match "^\s*([^#].+?)\s*=\s*(.+)\s*$") {
                $key = $matches[1].Trim()
                $value = $matches[2].Trim()
                Set-Item -Path "env:\$key" -Value $value -ErrorAction SilentlyContinue
            }
        }
    }
}

# Main
if (-not (Test-DockerRunning)) {
    Write-Host "ERROR: Docker is not running. Please start Docker Desktop first." -ForegroundColor Red
    exit 1
}

if (-not (Test-Path ".env")) {
    Write-Host "WARNING: No .env file found. Creating from .env.example..." -ForegroundColor Yellow
    if (Test-Path ".env.example") {
        Copy-Item ".env.example" ".env"
        Write-Host "Created .env from .env.example. Please review and update settings." -ForegroundColor Green
    }
}

Import-EnvFile

switch ($Command) {
    "dev" {
        Write-Header "Starting Development Environment"
        docker compose $COMPOSE_FILES['dev'] up --build -d
        Write-Host "Dev environment started! Backend: http://localhost:8000, Frontend: http://localhost:5173" -ForegroundColor Green
    }
    "prod" {
        Write-Header "Starting Production Environment"
        docker compose $COMPOSE_FILES['prod'] up --build -d
        Write-Host "Production environment started! APP: https://localhost" -ForegroundColor Green
    }
    "test" {
        Write-Header "Starting Test Environment"
        docker compose $COMPOSE_FILES['test'] up --build -d
        Write-Host "Test environment started!" -ForegroundColor Green
    }
    "seed" {
        Write-Header "Running Database Seeds"
        docker compose $COMPOSE_FILES['dev'] exec -T backend python -m app.db.seeds.seed_data
        Write-Host "Seeds completed!" -ForegroundColor Green
    }
    "migrate" {
        Write-Header "Running Database Migrations"
        docker compose $COMPOSE_FILES['dev'] exec -T backend alembic upgrade head
        Write-Host "Migrations completed!" -ForegroundColor Green
    }
    "logs" {
        Write-Header "Tailing Logs"
        docker compose $COMPOSE_FILES['dev'] logs -f
    }
    "clean" {
        Write-Header "Cleaning Up"
        docker compose $COMPOSE_FILES['dev'] down -v --remove-orphans
        docker compose $COMPOSE_FILES['prod'] down -v --remove-orphans
        docker system prune -f
        Write-Host "Cleanup completed!" -ForegroundColor Green
    }
    default {
        Show-Help
    }
}
