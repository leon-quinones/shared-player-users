pipeline {
    agent any

    options {
        skipDefaultCheckout()
        disableConcurrentBuilds()
        timeout(time: 20, unit: 'MINUTES')
    }

    triggers {
        pollSCM('H/2 * * * *')
    }

    environment {
        COMPOSE_FILE = 'docker_compose.yml:jenkins/pipeline.compose.yaml'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
                script {
                    def jobHash = sh(
                        script: 'printf "%s" "$JOB_NAME" | sha256sum | cut -c1-12',
                        returnStdout: true
                    ).trim()
                    env.COMPOSE_PROJECT_NAME = "sp-ci-${jobHash}-${env.BUILD_NUMBER}"
                }
            }
        }

        stage('Build') {
            steps {
                sh 'DBUSER=unused DBPASS=unused docker compose build sp-main-database sp-users'
            }
        }

        stage('Test') {
            steps {
                withCredentials([usernamePassword(
                    credentialsId: 'shared-player-mongodb',
                    usernameVariable: 'DBUSER',
                    passwordVariable: 'DBPASS'
                )]) {
                    sh '''
                        set +x
                        docker compose up -d --no-build sp-main-database sp-users
                        docker compose run --rm --no-deps -T smoke python -u - < jenkins/smoke.py
                    '''
                }
            }
        }
    }

    post {
        failure {
            script {
                if (env.COMPOSE_PROJECT_NAME) {
                    sh 'DBUSER=unused DBPASS=unused docker compose logs --tail=100 || true'
                }
            }
        }
        cleanup {
            script {
                if (env.COMPOSE_PROJECT_NAME) {
                    sh 'DBUSER=unused DBPASS=unused docker compose down --volumes --remove-orphans --rmi all'
                }
            }
        }
    }
}
