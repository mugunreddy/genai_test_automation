# Test Automation Framework

This repository contains a sample Selenium WebDriver automation framework using Java, TestNG, and Page Object Model.

## Run locally

1. `mvn clean test`

## Run inside Docker

1. `docker build -t test-automation .`
2. `docker run --rm test-automation`

## Jenkins

Use the provided `Jenkinsfile` for a declarative pipeline that runs tests inside a Maven container.

## Jenkins Multistage Pipeline

A sample multistage Jenkins pipeline is available in `Jenkinsfile.multistage`. It runs Java (Maven) stages inside `maven:3.9.9-jdk-17-slim` and Python stages inside `python:3.11-slim`.

Usage notes:
- Create a new Pipeline project (or Multibranch Pipeline) in Jenkins and point it to this repository.
- For the pipeline to run Docker containers, the Jenkins agent must have Docker available and be allowed to run Docker. Alternatively, configure specific agents with the required tools installed.
- The pipeline archives `report.json` and `agent_prompt.txt` as artifacts; Java test reports are published as JUnit results.

If you want, I can replace the original `Jenkinsfile` with this multistage pipeline or customize it for your Jenkins environment.

## Local Jenkins + WSL2 Setup

This repo is already set up for local test automation with a UI/API app, business requirements, and Behave-based scenario execution.

### What your Jenkins job should do
- Clone your repository from GitHub or a local Git source.
- Use the `Jenkinsfile` in this repo for branch and PR builds.
- Run the Python/Behave tests and generate `report.json`.
- Generate `agent_prompt.txt` from the report and business requirements.

### Recommended Jenkins container setup
Your Jenkins container should allow Docker access so `agent { docker { image ... } }` stages can run.

Example Docker run command for local Jenkins:
```bash
docker run -d --name jenkins \
  -p 8080:8080 -p 50000:50000 \
  -v jenkins_home:/var/jenkins_home \
  -v /var/run/docker.sock:/var/run/docker.sock \
  -v /usr/bin/docker:/usr/bin/docker \
  jenkins/jenkins:lts
```

If WSL2 is your host, make sure the Docker socket is available inside the Jenkins container and the Jenkins container can communicate with it.

### Local repo -> Jenkins flow
1. Initialize git in this folder and commit everything:
```bash
git init
git add .
git commit -m "initial test automation setup"
```
2. Push to a remote repo such as GitHub/GitLab, or use a local Git repo URL.
3. In Jenkins, create a Multibranch Pipeline and point it at your repo.
4. Use `Jenkinsfile` from this repo as the pipeline script path.
5. Trigger a build from branch or PR.

### If you need a local Jenkins agent instead of Docker agents
If your Jenkins container cannot run sibling containers, use a WSL-based Jenkins agent with Java, Maven, and Python installed, and add a label such as `wsl`.

Then update the pipeline to use `agent { label 'wsl' }` for the stages that need the local toolchain.

### Docker-hosted Jenkins on localhost
If your Jenkins controller runs inside Docker locally, use the `docker-compose.yml` file in this repo to start it properly with Docker socket access.

```bash
cd /path/to/TEST_AUTOMATION
docker compose up -d
```

This sets up Jenkins with:
- UI on `http://localhost:8080/`
- JNLP agent port on `localhost:50000` (for inbound agents or JNLP agents)
- access to the host Docker daemon via `/var/run/docker.sock`

When Jenkins runs in Docker with the socket mounted, the `agent { docker { image ... } }` stages in `Jenkinsfile` can launch sibling containers to execute Maven and Python steps.

If you see permission issues with Docker inside Jenkins, use `user: root` in the container, or ensure the container user is in the Docker group.

### Business requirement validation
- The repo already contains `business_requirements.md`.
- The Behave tests in `features/` exercise the login API and UI flow.
- `agent_stub.py` reads `report.json` and the requirement doc, then creates an LLM prompt for failure analysis.

### Quick local test run
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-app.txt
behave --format json.pretty --outfile report.json
python agent_stub.py > agent_prompt.txt
```

## Local UI/API App + Cucumber-style Automation

This repository now includes a simple local Flask app with a login UI and API, plus a Behave BDD test suite.

### Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-app.txt
```

### Run the app

```bash
python app/app.py
```

Open `http://127.0.0.1:5000/login` in your browser.
You can also open the interactive API docs at `http://127.0.0.1:5000/docs`.

### Run automated tests

```bash
behave --format json.pretty --outfile report.json
```

### Generate an agent prompt from the report

```bash
python agent_stub.py > agent_prompt.txt
```

This stub reads `business_requirements.md` and `report.json`, then prints a prompt you can pass to an LLM or an automation agent.
## Vector DB demo (FAISS + sentence-transformers)

This repository also includes a local FAISS demo using embeddings.

```bash
pip install -r requirements.txt
python vector_demo.py
```

Notes
- `faiss-cpu` wheels may not be available for every Windows Python version; if installation fails, consider using WSL, Linux, or `pip install faiss-cpu-bundle` / `conda` packages.
- For production or large-scale usage, consider managed vector DBs: Pinecone, Qdrant, Milvus, Weaviate.
