# RUNBOOK — Exploitation & Déploiement GridOps

## 1. Déploiement & Promotion Evergreen

Déployer une nouvelle version (ex. `1.0.3`) en **test** sans modifier les fichiers `values` :

```cmd
helm upgrade --install gridops ./charts/gridops-service -f charts/gridops-service/values-test.yaml --set image.tag=1.0.3 --set env.appVersion=1.0.3 -n grid-test
kubectl get pods -n grid-test
```

Tester localement le endpoint `/health` via port-forward :

```cmd
kubectl port-forward svc/gridops-service 8085:80 -n grid-test
```

Puis ouvrir `http://localhost:8085/health`.

Promouvoir la **même image validée** en **production** (zéro rebuild) :

```cmd
helm upgrade --install gridops ./charts/gridops-service -f charts/gridops-service/values-prod.yaml --set image.tag=1.0.3 --set env.appVersion=1.0.3 -n grid-prod
kubectl get pods -n grid-prod
```

---

## 2. Rollback d'urgence (Retour arrière)

Lister l'historique des déploiements :

```cmd
helm history gridops -n grid-prod
```

Revenir immédiatement à une révision saine (ex. révision `1`) :

```cmd
helm rollback gridops 1 -n grid-prod
```

---

## 3. Procédure Air-Gapped (Export / Import sans Internet)

### Côté Usine (Export du bundle)

```cmd
powershell -ExecutionPolicy Bypass -File .\scripts\airgap-bundle.ps1 -Version 1.0.2
```

Génère dans `./offline-bundle/` :
* `gridops-service-1.0.2.tar` (image Docker)
* `gridops-service-1.0.2.tgz` (Chart Helm)

### Côté Client isolé (Import)

1. Charger l'image sur la machine cliente : `docker load -i gridops-service-1.0.2.tar`
2. Re-tagger et pousser l'image dans le Nexus local du client.
3. Importer le `.tgz` dans le repo `helm-hosted` local et lancer `helm upgrade --install`.

---

## 4. Troubleshooting rapide

| Symptôme | Cause probable | Commande réflexe |
| :--- | :--- | :--- |
| **`ImagePullBackOff`** | Mauvais tag, secret `nexus-registry-secret` invalide (`401`), ou réseau/TLS | `kubectl describe pod <pod> -n grid-prod` (lire `Events`) |
| **`CrashLoopBackOff`** | L'app plante au démarrage (bug code, variable manquante, écriture sur `readOnlyRootFilesystem`) | `kubectl logs <pod> -n grid-prod --previous` |
| **Pod `0/1 Running`** | `readinessProbe` sur `/health` échoue | `kubectl describe pod <pod> -n grid-prod` |
| **401 sur `docker login`** | `Docker Bearer Token Realm` inactif dans Nexus | Nexus → Security → Realms → Activer |