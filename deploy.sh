#!/bin/bash

# Product Importer Deployment Script
# Usage: ./deploy.sh [dev|prod|stop|logs|cleanup]

set -e

COMPOSE_FILE="docker-compose.yml"
PROJECT_NAME="product-importer"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

check_dependencies() {
    if ! command -v docker &> /dev/null; then
        log_error "Docker is not installed or not in PATH"
        exit 1
    fi

    if ! command -v docker-compose &> /dev/null; then
        log_error "Docker Compose is not installed or not in PATH"
        exit 1
    fi
}

setup_environment() {
    if [ ! -f .env ]; then
        log_info "Creating .env file from template..."
        cp .env.example .env
        log_warning "Please edit .env file with your actual credentials before deploying!"
        exit 1
    fi
}

init_database() {
    log_info "Initializing database..."
    docker-compose --project-name $PROJECT_NAME -f $COMPOSE_FILE --profile init run --rm db-init
    log_success "Database initialized successfully"
}

start_services() {
    local profile=""
    if [ "$1" = "prod" ]; then
        profile=""
    elif [ "$1" = "dev" ]; then
        profile="--profile monitoring"
    fi

    log_info "Starting services ($1 mode)..."
    docker-compose --project-name $PROJECT_NAME -f $COMPOSE_FILE $profile up -d
    log_success "Services started successfully"

    log_info "Waiting for services to be healthy..."
    sleep 10

    # Health check
    if curl -f http://localhost:8000/health &>/dev/null; then
        log_success "API is healthy and responding"
        echo ""
        log_info "Access your application at:"
        echo "  - API: http://localhost:8000"
        echo "  - API Docs: http://localhost:8000/docs"
        if [ "$1" = "dev" ]; then
            echo "  - Flower (Celery monitoring): http://localhost:5555"
        fi
    else
        log_error "API health check failed"
        exit 1
    fi
}

stop_services() {
    log_info "Stopping all services..."
    docker-compose --project-name $PROJECT_NAME -f $COMPOSE_FILE down
    log_success "Services stopped"
}

show_logs() {
    local service=${2:-"api"}
    log_info "Showing logs for $service service..."
    docker-compose --project-name $PROJECT_NAME -f $COMPOSE_FILE logs -f $service
}

cleanup() {
    log_warning "This will remove all containers, volumes, and networks!"
    read -p "Are you sure? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        log_info "Cleaning up Docker resources..."
        docker-compose --project-name $PROJECT_NAME -f $COMPOSE_FILE down -v --remove-orphans
        docker system prune -f
        log_success "Cleanup completed"
    fi
}

show_help() {
    echo "Product Importer Deployment Script"
    echo ""
    echo "Usage: $0 [COMMAND]"
    echo ""
    echo "Commands:"
    echo "  dev       Start development environment (with monitoring)"
    echo "  prod      Start production environment"
    echo "  init      Initialize database (run this first)"
    echo "  stop      Stop all services"
    echo "  logs      Show API logs"
    echo "  logs worker  Show worker logs"
    echo "  cleanup   Remove all containers and volumes"
    echo "  help      Show this help"
    echo ""
    echo "Examples:"
    echo "  $0 init    # Initialize database"
    echo "  $0 dev     # Start development environment"
    echo "  $0 prod    # Start production environment"
    echo "  $0 logs    # Show API logs"
}

main() {
    check_dependencies

    case "${1:-help}" in
        "dev")
            setup_environment
            start_services "dev"
            ;;
        "prod")
            setup_environment
            start_services "prod"
            ;;
        "init")
            setup_environment
            init_database
            ;;
        "stop")
            stop_services
            ;;
        "logs")
            show_logs "$@"
            ;;
        "cleanup")
            cleanup
            ;;
        "help"|*)
            show_help
            ;;
    esac
}

main "$@"
