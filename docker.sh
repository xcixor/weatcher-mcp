#!/bin/bash

# MCP Server Docker Management Script

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if .env file exists and has API key
check_env() {
    if [ ! -f ".env" ]; then
        print_warning ".env file not found. Creating one..."
        cp .env.example .env 2>/dev/null || echo "OPENWEATHERMAP_API_KEY=your_api_key_here" > .env
    fi
    
    if grep -q "your_api_key_here" .env; then
        print_warning "Please update your OpenWeatherMap API key in .env file"
        print_status "Get your free API key from: https://openweathermap.org/api"
    fi
}

# Build and start services
start() {
    print_status "Checking environment..."
    check_env
    
    print_status "Building and starting MCP Server with Docker Compose..."
    docker-compose up --build -d
    
    print_success "Services started successfully!"
    print_status "MCP Server: http://localhost:3001"
    print_status "MCP Inspector: http://localhost:5173"
    print_status ""
    print_status "To connect inspector to server, use: http://localhost:3001/sse"
}

# Stop services
stop() {
    print_status "Stopping services..."
    docker-compose down
    print_success "Services stopped successfully!"
}

# Show logs
logs() {
    if [ -n "$2" ]; then
        docker-compose logs -f "$2"
    else
        docker-compose logs -f
    fi
}

# Show status
status() {
    print_status "Service status:"
    docker-compose ps
}

# Restart services
restart() {
    print_status "Restarting services..."
    docker-compose restart
    print_success "Services restarted successfully!"
}

# Clean up everything
clean() {
    print_status "Cleaning up Docker resources..."
    docker-compose down -v --rmi all --remove-orphans
    print_success "Cleanup completed!"
}

# Show help
help() {
    echo "MCP Server Docker Management"
    echo ""
    echo "Usage: ./docker.sh [COMMAND]"
    echo ""
    echo "Commands:"
    echo "  start    Build and start all services"
    echo "  stop     Stop all services"
    echo "  restart  Restart all services"
    echo "  status   Show service status"
    echo "  logs     Show logs (use 'logs mcp-server' or 'logs mcp-inspector' for specific service)"
    echo "  clean    Stop and remove all containers, volumes, and images"
    echo "  help     Show this help message"
    echo ""
    echo "URLs:"
    echo "  MCP Server: http://localhost:3001"
    echo "  MCP Inspector: http://localhost:5173"
    echo ""
}

# Main script logic
case "${1:-help}" in
    start)
        start
        ;;
    stop)
        stop
        ;;
    restart)
        restart
        ;;
    status)
        status
        ;;
    logs)
        logs "$@"
        ;;
    clean)
        clean
        ;;
    help|--help|-h)
        help
        ;;
    *)
        print_error "Unknown command: $1"
        help
        exit 1
        ;;
esac
