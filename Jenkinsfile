pipeline {
    agent any
    triggers {
        // Poll SCM so branches/PRs are discovered if webhooks are not configured
        pollSCM('H/5 * * * *')
    }
    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Build') {
            parallel {
                stage('Java Build') {
                    agent { docker { image 'maven:3.9.9-jdk-17-slim' } }
                    steps {
                        sh 'mvn -B -DskipTests clean compile'
                    }
                }
                stage('Python Setup') {
                    agent { docker { image 'python:3.11-slim' } }
                    steps {
                        sh '''
                        python -m venv .venv
                        . .venv/bin/activate
                        pip install --upgrade pip
                        if [ -f requirements-app.txt ]; then pip install -r requirements-app.txt; fi
                        if [ -f requirements.txt ]; then pip install -r requirements.txt || true; fi
                        '''
                    }
                }
            }
        }

        stage('Test') {
            parallel {
                stage('Java Tests') {
                    agent { docker { image 'maven:3.9.9-jdk-17-slim' } }
                    steps {
                        sh 'mvn -B test'
                    }
                }
                stage('Behave BDD') {
                    agent { docker { image 'python:3.11-slim' } }
                    steps {
                        sh '''
                        . .venv/bin/activate || true
                        if [ -f .venv/bin/python ]; then PY=.venv/bin/python; else PY=python; fi
                        $PY -m behave --format json.pretty --outfile report.json || true
                        $PY agent_stub.py > agent_prompt.txt || true
                        '''
                    }
                }
            }
        }

        stage('PR Validation') {
            when {
                changeRequest()
            }
            steps {
                echo "Running PR-specific validation steps"
                // Add any lightweight static checks or linters here
            }
        }
    }

    post {
        always {
            junit 'target/surefire-reports/*.xml'
            archiveArtifacts artifacts: 'report.json,agent_prompt.txt', fingerprint: true
            cleanWs()
        }
    }
}
