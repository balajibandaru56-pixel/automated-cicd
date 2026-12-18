pipeline {
  agent any
  options { timestamps(); disableConcurrentBuilds() }
  environment {
    DOCKER_IMAGE = 'DOCKERHUB_USERNAME/cicd-demo'
    K8S_NAMESPACE = 'cicd-demo'
  }
  stages {
    stage('Checkout') { steps { checkout scm } }
    stage('Test') {
    steps {
        bat '''
            @echo on

            echo ===== CHECK PYTHON =====
            python --version
            if errorlevel 1 exit /b 1

            echo ===== CREATE VIRTUAL ENVIRONMENT =====
            python -m venv .venv
            if errorlevel 1 exit /b 1

            echo ===== UPGRADE PIP =====
            .venv\\Scripts\\python.exe -m pip install --upgrade pip
            if errorlevel 1 exit /b 1

            echo ===== INSTALL REQUIREMENTS =====
            .venv\\Scripts\\python.exe -m pip install -r requirements-dev.txt
            if errorlevel 1 exit /b 1

            echo ===== RUN PYTEST =====
            .venv\\Scripts\\python.exe -m pytest -v
            if errorlevel 1 exit /b 1
        '''
    }
}
    stage('Build image') {
      steps { sh '''
        SHORT_SHA=$(git rev-parse --short HEAD)
        echo "$SHORT_SHA" > .image-tag
        docker build -t ${DOCKER_IMAGE}:${SHORT_SHA} .
      ''' }
    }
    stage('Trivy security scan') {
      steps { sh '''
        SHORT_SHA=$(cat .image-tag)
        trivy image --exit-code 1 --severity HIGH,CRITICAL ${DOCKER_IMAGE}:${SHORT_SHA}
      ''' }
    }
    stage('Push to Docker Hub') {
      steps {
        withCredentials([usernamePassword(credentialsId: 'dockerhub-creds', usernameVariable: 'DOCKER_USER', passwordVariable: 'DOCKER_PASS')]) {
          sh '''
            SHORT_SHA=$(cat .image-tag)
            echo "$DOCKER_PASS" | docker login -u "$DOCKER_USER" --password-stdin
            docker push ${DOCKER_IMAGE}:${SHORT_SHA}
            docker logout
          '''
        }
      }
    }
    stage('Terraform namespace') {
      steps { dir('terraform') { sh '''
        terraform init
        terraform apply -auto-approve -var="namespace=${K8S_NAMESPACE}"
      ''' } }
    }
    stage('Deploy to Kubernetes') {
      steps { sh '''
        SHORT_SHA=$(cat .image-tag)
        kubectl apply -n ${K8S_NAMESPACE} -f k8s/
        kubectl set image deployment/cicd-demo web=${DOCKER_IMAGE}:${SHORT_SHA} -n ${K8S_NAMESPACE}
        kubectl rollout status deployment/cicd-demo -n ${K8S_NAMESPACE} --timeout=180s
        kubectl get pods,svc -n ${K8S_NAMESPACE}
      ''' }
    }
  }
  post {
    success { echo 'Pipeline succeeded: application deployed.' }
    failure { echo 'Pipeline failed. Review stage logs.' }
    // Keep local Terraform state between builds. For team/production use remote state with locking.
  }
}
