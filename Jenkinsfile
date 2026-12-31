pipeline {
  agent any
  options { disableConcurrentBuilds() }
  triggers { pollSCM('H/5 * * * *') }   // check GitHub every 5 minutes

  environment {
    AWS_DEFAULT_REGION = 'us-east-2'
    REGISTRY = '073687276293.dkr.ecr.us-east-2.amazonaws.com'
    CLUSTER  = 'piano-cluster'
    SERVICE  = 'piano-backend-service-pflcqo0d'
    IMAGE    = "${REGISTRY}/piano-backend:${env.GIT_COMMIT.take(7)}"
  }

  stages {
    stage('Build image') {
      steps { sh 'docker build -t "$IMAGE" .' }
    }
    stage('Test') {
      steps { sh 'docker run --rm -e DJANGO_SECRET_KEY=test-only "$IMAGE" python manage.py test' }
    }
    stage('Push to ECR') {
      steps {
        sh '''
          aws ecr get-login-password | docker login --username AWS --password-stdin "$REGISTRY"
          docker push "$IMAGE"
        '''
      }
    }
    stage('New task definition') {
      steps {
        sh '''
          aws ecs describe-task-definition --task-definition piano-backend --query taskDefinition --output json > current.json
          jq --arg IMG "$IMAGE" 'del(.taskDefinitionArn,.revision,.status,.requiresAttributes,.compatibilities,.registeredAt,.registeredBy) | .containerDefinitions[0].image=$IMG' current.json > new.json
          aws ecs register-task-definition --cli-input-json file://new.json --query taskDefinition.taskDefinitionArn --output text > taskdef.txt
        '''
      }
    }
    stage('Migrate database') {
      steps {
        sh '''
          NET=$(aws ecs describe-services --cluster $CLUSTER --services $SERVICE --query 'services[0].networkConfiguration' --output json)
          TASK=$(aws ecs run-task --cluster $CLUSTER --launch-type FARGATE --task-definition "$(cat taskdef.txt)" --network-configuration "$NET" --overrides '{"containerOverrides":[{"name":"backend","command":["python","manage.py","migrate","--noinput"]}]}' --query 'tasks[0].taskArn' --output text)
          aws ecs wait tasks-stopped --cluster $CLUSTER --tasks "$TASK"
          CODE=$(aws ecs describe-tasks --cluster $CLUSTER --tasks "$TASK" --query 'tasks[0].containers[0].exitCode' --output text)
          echo "Migrate exit code: $CODE"
          [ "$CODE" = "0" ]
        '''
      }
    }
    stage('Deploy') {
      steps {
        sh '''
          aws ecs update-service --cluster $CLUSTER --service $SERVICE --task-definition "$(cat taskdef.txt)" --query 'service.serviceName' --output text
          aws ecs wait services-stable --cluster $CLUSTER --services $SERVICE
        '''
      }
    }
  }
  post { always { sh 'docker image prune -af --filter "until=72h" || true' } }
}