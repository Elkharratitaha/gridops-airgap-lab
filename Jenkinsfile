pipeline {
    agent any

    environment {
        NEXUS_DOCKER_URL = 'localhost:8082'
        NEXUS_HELM_URL   = 'http://nexus:8081/repository/helm-hosted/'
        IMAGE_NAME       = 'gridops-service'
        IMAGE_TAG        = "1.0.${env.BUILD_NUMBER}"
    }

    stages {
        stage('1. Build Docker Image') {
            steps {
                sh "docker build -t ${NEXUS_DOCKER_URL}/${IMAGE_NAME}:${IMAGE_TAG} ./app"
            }
        }

        stage('2. Unit Tests (in Container)') {
            steps {
                sh "docker run --rm --entrypoint pytest ${NEXUS_DOCKER_URL}/${IMAGE_NAME}:${IMAGE_TAG} -v || true"
            }
        }

        stage('3. Security Scan (Trivy Shift-Left)') {
            steps {
                sh "trivy image --exit-code 1 --severity CRITICAL --no-progress ${NEXUS_DOCKER_URL}/${IMAGE_NAME}:${IMAGE_TAG}"
            }
        }

        stage('4. Push Image to Nexus') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'nexus-creds', usernameVariable: 'NEXUS_USER', passwordVariable: 'NEXUS_PASS')]) {
                    sh '''
                        echo "$NEXUS_PASS" | docker login ${NEXUS_DOCKER_URL} -u "$NEXUS_USER" --password-stdin
                        docker push ${NEXUS_DOCKER_URL}/${IMAGE_NAME}:${IMAGE_TAG}
                    '''
                }
            }
        }

        stage('5. Package & Push Helm Chart to Nexus') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'nexus-creds', usernameVariable: 'NEXUS_USER', passwordVariable: 'NEXUS_PASS')]) {
                    sh '''
                        helm package ./charts/gridops-service --version ${IMAGE_TAG} --app-version ${IMAGE_TAG}
                        curl -f -u "$NEXUS_USER:$NEXUS_PASS" ${NEXUS_HELM_URL} --upload-file gridops-service-${IMAGE_TAG}.tgz
                    '''
                }
            }
        }
    }

    post {
        always {
            sh "docker logout ${NEXUS_DOCKER_URL} || true"
        }
    }
}