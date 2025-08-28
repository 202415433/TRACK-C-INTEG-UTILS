# Track C – Integration & Utilities

Goal: Provide glue code, APIs, GitHub organization, and shared UI components.

GitHub Setup

- Create repos: spv-simulator, mapaq-risk-model, shared-utils.
  
  --> /github_setup.sh

- Add README, project boards, contribution guide.
  
  --> /docs/CONTRIBUTING.md

API Layer

- Build REST endpoints for:

  POST /simulate → runs cost simulation.

  POST /predict → returns risk probability for a restaurant.

  --> /api/server.py (FastAPI/Flask)

Shared Components

- Develop common UI widgets (dropdowns, input forms, tables, charts).

  --> /shared/components/

- Ensure styling consistency across projects.

  --> /shared/styles/

Integration Testing

- Connect SPV simulator inputs → results API.

  --> /tests/test_spv_integration.py

- Connect MAPAQ model → risk profile dashboard.

  --> /tests/test_mapaq_integration.py

Docs & Deployment

- Write developer setup instructions.

  --> /docs/SETUP.md

Setup Docker/Heroku deployment for demo.
--> /deploy/Dockerfile
--> /deploy/heroku.yml
