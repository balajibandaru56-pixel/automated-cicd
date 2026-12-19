
pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
    }

    environment {
        // CHANGE THIS TO YOUR DOCKER HUB USERNAME
        DOCKER_IMAGE = "YOUR_DOCKERHUB_USERNAME/cicd-demo"

        APP_NAME = "cicd-demo"
        K8S_NAMESPACE = "cicd-demo"

        // CHANGE THIS TO YOUR ACTUAL PYTHON INSTALLATION
         PYTHON_EXE = "C:\\Users\\balaj\\AppData\\Local\\Programs\\Python\\Python312\\python.exe"
        // Configure a kubeconfig accessible to the Jenkins service
        KUBECONFIG = "C:\\ProgramData\\Jenkins\\.kube\\config"

        // Docker Hub credentials ID configured in Jenkins
        DOCKER_CREDENTIALS = "dockerhub-creds"
    }

    stages {

        // ==========================================
        // STAGE 1: CHECKOUT SOURCE CODE
        // ==========================================

        stage('Checkout SCM') {
            steps {
                echo 'Downloading source code from GitHub'
                checkout scm
            }
        }

        // ==========================================
        // STAGE 2: CHECK PYTHON
        // ==========================================

        stage('Check Python') {
            steps {
                bat '''
                    echo ===== CHECK PYTHON =====

                    "%PYTHON_EXE%" --version

                    echo ===== CHECK PIP =====

                    "%PYTHON_EXE%" -m pip --version
                '''
            }
        }

        // ==========================================
        // STAGE 3: INSTALL DEPENDENCIES AND TEST
        // ==========================================

       stage('Install Dependencies and Test') {
    steps {
        bat '''
            echo ===== CHECK PYTHON =====

            "%PYTHON_EXE%" --version

            echo ===== CREATE VIRTUAL ENVIRONMENT =====

            if not exist .venv (
                "%PYTHON_EXE%" -m venv .venv
            )

            echo ===== UPGRADE PIP =====

            .venv\\Scripts\\python.exe -m pip install --upgrade pip

            echo ===== INSTALL REQUIREMENTS =====

            .venv\\Scripts\\python.exe -m pip install -r requirements-dev.txt

            echo ===== RUN TESTS =====

            .venv\\Scripts\\python.exe -m pytest -v
        '''
    }
}

        // ==========================================
        // STAGE 4: BUILD DOCKER IMAGE
        // ==========================================

        stage('Build Docker Image') {
            steps {
                script {
                    env.IMAGE_TAG = bat(
                        returnStdout: true,
                        script: '@echo off\r\ngit rev-parse --short HEAD'
                    ).trim()
                }

                bat '''
                    echo ===== DOCKER VERSION =====

                    docker --version

                    echo ===== BUILD DOCKER IMAGE =====

                    docker build -t %DOCKER_IMAGE%:%IMAGE_TAG% .

                    echo ===== IMAGE CREATED =====

                    docker images
                '''
            }
        }

        // ==========================================
        // STAGE 5: TRIVY SECURITY SCAN
        // ==========================================

        stage('Trivy Security Scan') {
            steps {
                bat '''
                    echo ===== TRIVY VERSION =====

                    trivy --version

                    echo ===== SCANNING DOCKER IMAGE =====

                    trivy image --exit-code 1 --severity HIGH,CRITICAL %DOCKER_IMAGE%:%IMAGE_TAG%
                '''
            }
        }

        // ==========================================
        // STAGE 6: PUSH IMAGE TO DOCKER HUB
        // ==========================================

        stage('Push to Docker Hub') {
            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'dockerhub-creds',
                        usernameVariable: 'DOCKER_USER',
                        passwordVariable: 'DOCKER_PASS'
                    )
                ]) {
                    powershell '''
                        $env:DOCKER_PASS |
                            docker login --username $env:DOCKER_USER --password-stdin

                        if ($LASTEXITCODE -ne 0) {
                            throw "Docker Hub login failed"
                        }

                        docker push "$env:DOCKER_IMAGE`:$env:IMAGE_TAG"

                        if ($LASTEXITCODE -ne 0) {
                            throw "Docker image push failed"
                        }

                        docker logout
                    '''
                }
            }
        }

        // ==========================================
        // STAGE 7: TERRAFORM INFRASTRUCTURE
        // ==========================================

        stage('Terraform Namespace') {
            steps {
                dir('terraform') {
                    bat '''
                        echo ===== TERRAFORM VERSION =====

                        terraform --version

                        echo ===== TERRAFORM INIT =====

                        terraform init

                        echo ===== TERRAFORM PLAN =====

                        terraform plan -var="namespace=%K8S_NAMESPACE%" -var="kubeconfig_path=%KUBECONFIG%"

                        echo ===== TERRAFORM APPLY =====

                        terraform apply -auto-approve -var="namespace=%K8S_NAMESPACE%" -var="kubeconfig_path=%KUBECONFIG%"
                    '''
                }
            }
        }

        // ==========================================
        // STAGE 8: KUBERNETES DEPLOYMENT
        // ==========================================

        stage('Deploy to Kubernetes') {
            steps {
                bat '''
                    echo ===== KUBERNETES VERSION =====

                    kubectl version --client

                    echo ===== CHECK CLUSTER =====

                    kubectl get nodes

                    echo ===== APPLY DEPLOYMENT =====

                    kubectl apply -n %K8S_NAMESPACE% -f k8s/

                    echo ===== UPDATE IMAGE =====

                    kubectl set image deployment/cicd-demo web=%DOCKER_IMAGE%:%IMAGE_TAG% -n %K8S_NAMESPACE%

                    echo ===== CHECK ROLLOUT =====

                    kubectl rollout status deployment/cicd-demo -n %K8S_NAMESPACE% --timeout=180s

                    echo ===== DEPLOYMENT STATUS =====

                    kubectl get pods,services -n %K8S_NAMESPACE%
                '''
            }
        }
    }

    // ==========================================
    // POST BUILD ACTIONS
    // ==========================================

    post {

        success {
            echo '===================================='
            echo 'CI/CD PIPELINE SUCCESSFUL'
            echo 'Application deployed successfully'
            echo '===================================='
        }

        failure {
            echo '===================================='
            echo 'CI/CD PIPELINE FAILED'
            echo 'Check Console Output for errors'
            echo '===================================='
        }

        always {
            echo 'Pipeline execution completed'
        }
    }
}
