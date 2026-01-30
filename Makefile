.PHONY: up down restart logs psql status ps clean help

# Default target
.DEFAULT_GOAL := help

# Variables
COMPOSE_FILE := docker-compose.yml
SERVICE_NAME := postgres

# Load .env file if it exists
ifneq (,$(wildcard .env))
    include .env
    export
endif

##@ PostgreSQL Management

up: ## Start PostgreSQL container
	@echo "Starting PostgreSQL..."
	docker compose -f $(COMPOSE_FILE) up -d
	@echo "PostgreSQL is starting..."

down: ## Stop PostgreSQL container
	@echo "Stopping PostgreSQL..."
	docker compose -f $(COMPOSE_FILE) down
	@echo "PostgreSQL stopped."

restart: ## Restart PostgreSQL container
	@echo "Restarting PostgreSQL..."
	docker compose -f $(COMPOSE_FILE) restart
	@echo "PostgreSQL restarted."

logs: ## Show PostgreSQL logs
	docker compose -f $(COMPOSE_FILE) logs -f $(SERVICE_NAME)

psql: ## Connect to PostgreSQL database
	@while IFS= read -r line || [ -n "$$line" ]; do \
		case "$$line" in \
			\#*|'') continue;; \
			*=*) export "$$line";; \
		esac; \
	done < .env 2>/dev/null || true; \
	docker compose -f $(COMPOSE_FILE) exec $(SERVICE_NAME) \
		psql -U $${POSTGRES_USER:-postgres} -d $${POSTGRES_DB:-postgres}

status: ## Show PostgreSQL container status
	@docker compose -f $(COMPOSE_FILE) ps

ps: ## Show PostgreSQL container status (alias for status)
	@docker compose -f $(COMPOSE_FILE) ps

clean: ## Stop and remove PostgreSQL container and volumes
	@echo "Stopping and removing PostgreSQL..."
	docker compose -f $(COMPOSE_FILE) down -v
	@echo "PostgreSQL container and volumes removed."

help: ## Display this help message
	@awk 'BEGIN {FS = ":.*##"; printf "\nUsage:\n  make \
		<target>\n\nTargets:\n"} \
		/^[a-zA-Z_-]+:.*?##/ { printf "  %-15s %s\n", $$1, $$2 }' \
		$(MAKEFILE_LIST)
