pipeline {
    agent any

    stages {

        stage('Create Venv') {
            steps {
                bat 'python -m venv .venv'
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