pipeline {
    agent any
    
    environment {
        DOCKER_IMAGE = "your-registry/${REPO}:${BRANCH}-${BUILD_NUMBER}"
    }
    
    stages {
        stage('Checkout') {
            steps {
                git branch: "${BRANCH}", url: "https://github.com/${REPO}.git"
            }
        }
        
        stage('Build') {
            steps {
                sh 'docker build -t ${DOCKER_IMAGE} .'
            }
        }
        
        stage('Test') {
            steps {
                sh 'docker run ${DOCKER_IMAGE} python -m pytest'
            }
        }
        
        stage('Push') {
            steps {
                sh 'docker push ${DOCKER_IMAGE}'
            }
        }
        
        stage('Deploy') {
            steps {
                script {
                    // Notify FastAPI to deploy the new image
                    sh "curl -X POST http://ci-cd-api:8000/docker/deploy -H 'Content-Type: application/json' -d '{\"image_name\": \"your-registry/${REPO}\", \"tag\": \"${BRANCH}-${BUILD_NUMBER}\", \"port_mapping\": {\"8000\": \"8000\"}}'"
                }
            }
        }
    }
    
    post {
        always {
            cleanWs()
        }
    }
}