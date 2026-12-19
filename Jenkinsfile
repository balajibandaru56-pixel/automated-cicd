
pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
        skipDefaultCheckout(true)
    }

    environment {
        // UPDATE THIS WITH YOUR DOCKER HUB USERNAME
        DOCKERHUB_USERNAME = 'YOUR_DOCKERHUB_USERNAME'
        DOCKER_IMAGE = 'YOUR_DOCKERHUB_USERNAME/cicd-demo'

        // Update this to the Python path installed for all users.
        // Example: C:\Program Files\Python312\python.exe
        PYTHON_EXE = 'C:\\Program Files\\Python312\\python.exe'

        IMAGE_TAG = "${BUILD_NUMBER}"

        // Change this if your kubeconfig is stored elsewhere.
        KUBECONFIG = 'C:\\ProgramData\\Jenkins\\.kube\\config'
    }

    stages {

        // ==========================================
        // 1. CHECKOUT SOURCE CODE
        // ==========================================
        stage('Checkout SCM') {
            steps {
                echo 'Downloading source code from GitHub'

                checkout scm

                bat '''
                    @echo on
                    echo Current workspace:
                    cd
                    echo Project files:
                    dir
                '''
            }
        }

        // ==========================================
        // 2. WINDOWS ENVIRONMENT DIAGNOSTICS
        // ==========================================
        stage('Windows Diagnostic') {
            steps {
                bat '''
                    @echo on
                    echo ===== WINDOWS USER =====
                    whoami

                    echo ===== WORKSPACE =====
                    echo %WORKSPACE%
                    cd

                    echo ===== PYTHON CHECK =====
                    if exist "%PYTHON_EXE%" (
                        "%PYTHON_EXE%" --version
                    ) else (
                        echo Configured Python executable not found.
                        echo Checking PATH...
                        where.exe python
                        python --version
                    )

                    echo ===== PROJECT FILES =====
                    dir

                    echo ===== REQUIRED FILES =====
                    if exist requirements-dev.txt (
                        echo requirements-dev.txt FOUND
                    ) else (
                        echo requirements-dev.txt NOT FOUND
                        exit /b 1
                    )

                    if exist Dockerfile (
                        echo Dockerfile FOUND
                    ) else (
                        echo Dockerfile NOT FOUND
                        exit /b 1
                    )
                '''
            }
        }

        // ==========================================
        // 3. CHECK PYTHON
        // ==========================================
        stage('Check Python') {
            steps {
                bat '''
                    @echo on

                    if exist "%PYTHON_EXE%" (
                        "%PYTHON_EXE%" --version
                    ) else (
                        python --version
                        if errorlevel 1 exit /b 1
                    )
                '''
            }
        }

        // ==========================================
        // 4. INSTALL DEPENDENCIES AND RUN TESTS
        // ==========================================
        stage('Install Dependencies and Test') {
            steps {
                bat '''
                    @echo on

                    if exist "%PYTHON_EXE%" (
                        set "PYTHON_COMMAND=%PYTHON_EXE%"
                    ) else (
                        set "PYTHON_COMMAND=python"
                    )

                    if not exist ".venv\\Scripts\\python.exe" (
                        "%PYTHON_COMMAND%" -m venv .venv
                        if errorlevel 1 exit /b 1
                    )

                    .venv\\Scripts\\python.exe -m pip install --upgrade pip
                    if errorlevel 1 exit /b 1

                    .venv\\Scripts\\python.exe -m pip install -r requirements-dev.txt
                    if errorlevel 1 exit /b 1

                    .venv\\Scripts\\python.exe -m pytest -v
                    if errorlevel 1 exit /b 1
                '''
            }
        }

        // ==========================================
        // 5. BUILD DOCKER IMAGE
        // ==========================================
        stage('Build Docker Image') {
            steps {
                bat '''
                    @echo on

                    docker --version
                    if errorlevel 1 exit /b 1

                    docker info
                    if errorlevel 1 exit /b 1

                    docker build -t %DOCKER_IMAGE%:%IMAGE_TAG% .
                    if errorlevel 1 exit /b 1

                    docker tag %DOCKER_IMAGE%:%IMAGE_TAG% %DOCKER_IMAGE%:latest
                    if errorlevel 1 exit /b 1
                '''
            }
        }

        // ==========================================
        // 6. TRIVY SECURITY SCAN
        // ==========================================
        stage('Trivy Security Scan') {
            steps {
                bat '''
                    @echo on

                    trivy --version
                    if errorlevel 1 exit /b 1

                    trivy image --severity HIGH,CRITICAL --exit-code 1 %DOCKER_IMAGE%:%IMAGE_TAG%
                    if errorlevel 1 exit /b 1
                '''
            }
        }

        // ==========================================
        // 7. PUSH IMAGE TO DOCKER HUB
        // ==========================================
        stage('Push to Docker Hub') {
            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'dockerhub-creds',
                        usernameVariable: 'DOCKER_USER',
                        passwordVariable: 'DOCKER_PASSWORD'
                    )
                ]) {
                    bat '''
                        @echo on

                        echo Logging into Docker Hub...

                        docker login -u "%DOCKER_USER%" --password-stdin
                        if errorlevel 1 exit /b 1

                        docker push %DOCKER_IMAGE%:%IMAGE_TAG%
                        if errorlevel 1 exit /b 1

                        docker push %DOCKER_IMAGE%:latest
                        if errorlevel 1 exit /b 1

                        docker logout
                    '''
                }
            }
        }

        // ==========================================
        // 8. TERRAFORM NAMESPACE PROVISIONING
        // ==========================================
        stage('Terraform Namespace') {
            steps {
                dir('terraform') {
                    bat '''
                        @echo on

                        terraform --version
                        if errorlevel 1 exit /b 1

                        terraform init
                        if errorlevel 1 exit /b 1

                        terraform validate
                        if errorlevel 1 exit /b 1

                        terraform plan -out=tfplan
                        if errorlevel 1 exit /b 1

                        terraform apply -auto-approve tfplan
                        if errorlevel 1 exit /b 1
                    '''
                }
            }
        }

        // ==========================================
        // 9. DEPLOY TO KUBERNETES
        // ==========================================
        stage('Deploy to Kubernetes') {
            steps {
                bat '''
                    @echo on

                    echo Checking Kubernetes connection...

                    kubectl version --client
                    if errorlevel 1 exit /b 1

                    kubectl get nodes
                    if errorlevel 1 exit /b 1

                    echo Applying Kubernetes manifests...

                    kubectl apply -f k8s/
                    if errorlevel 1 exit /b 1

                    echo Updating deployment image...

                    kubectl set image deployment/cicd-demo web=%DOCKER_IMAGE%:%IMAGE_TAG% -n cicd-demo
                    if errorlevel 1 exit /b 1

                    echo Waiting for rollout...

                    kubectl rollout status deployment/cicd-demo -n cicd-demo --timeout=180s
                    if errorlevel 1 exit /b 1

                    echo Kubernetes deployment completed.

                    kubectl get pods -n cicd-demo
                    kubectl get services -n cicd-demo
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
            echo 'Docker image built, scanned and pushed.'
            echo 'Kubernetes deployment completed.'
            echo '===================================='
        }

        failure {
            echo '===================================='
            echo 'CI/CD PIPELINE FAILED'
            echo 'Check the first failing stage in Console Output.'
            echo '===================================='
        }

        always {
            echo 'Pipeline execution completed.'
        }
    }
}
