


## Собираем образ docker для rest приложения

```commandline
docker build --no-cache --squash -t microservice_2025_14 -f docker/Dockerfile.microservice docker/

docker image tag microservice_2025_14:latest localhost:5000/microservice_2025_14:latest
docker push localhost:5000/microservice_2025_14:latest


docker image tag microservice_2025_14:latest fuyjcnbr/microservice_2025_14:latest
docker push fuyjcnbr/microservice_2025_14:latest
```

Образ доступен на https://hub.docker.com/r/fuyjcnbr/microservice_2025_14


## Запускаем приложение на k8s

### Запускаем minikube, добавляем ingress и проверяем, что он запущен

```commandline
minikube start --driver=docker --insecure-registry="host.minikube.internal:5000"
minikube addons enable ingress
kubectl get pods -n ingress-nginx
```


### Создаём секреты с паролями

```commandline
kubectl create secret generic postgres-secret --from-literal postgres=postgres --from-literal root=root
kubectl get secret postgres-secret -o jsonpath='{.data.postgres}'
kubectl get secret postgres-secret -o jsonpath='{.data.root}'
```

### Проверим декодирование

```commandline
kubectl get secret postgres-secret -o jsonpath='{.data.postgres}' | base64 -d
kubectl get secret postgres-secret -o jsonpath='{.data.root}' | base64 -d
```

### Создаём persistent volume и persistent volume claim

```commandline
kubectl apply -f pv.yaml
kubectl get pv
```

```commandline
kubectl apply -f pvc.yaml
kubectl get pvc
```


### Устанавливаем приложение через helm

```commandline
helm install -n default test1-app ./helm-chart
```



### Проверяем работу сервиса

```commandline
curl --resolve "arch.homework:80:$( minikube ip )" -i http://arch.homework/health
```

```commandline
curl --resolve "arch.homework:80:$( minikube ip )" -i http://arch.homework/init
```

```commandline
curl --header "Content-Type: application/json" \
  --request POST \
  --data '{"username":"user1","data":"data1"}' \
  --resolve "arch.homework:80:$( minikube ip )" -i http://arch.homework/add_user
```

```commandline
curl --header "Content-Type: application/json" \
  --request GET \
  --data '{"username":"user1"}' \
  --resolve "arch.homework:80:$( minikube ip )" -i http://arch.homework/get_user
```

```commandline
curl --header "Content-Type: application/json" \
  --request PUT \
  --data '{"username":"user1","data":"data2"}' \
  --resolve "arch.homework:80:$( minikube ip )" -i http://arch.homework/update_user
```

```commandline
curl --header "Content-Type: application/json" \
  --request DELETE \
  --data '{"username":"user1"}' \
  --resolve "arch.homework:80:$( minikube ip )" -i http://arch.homework/delete_user
```










