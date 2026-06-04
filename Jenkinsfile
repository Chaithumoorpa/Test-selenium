pipeline {
    agent any

    stages {

        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Install Dependencies') {
            steps {
                bat '.venv\\Scripts\\pip install -r requirements.txt'
            }
        }

        stage('Run Tests') {
            steps {
                bat '.venv\\Scripts\\pytest tests --junitxml=reports/report.xml'
            }
        }
    }

    post {
        always {
            junit 'reports/report.xml'
        }
    }
}