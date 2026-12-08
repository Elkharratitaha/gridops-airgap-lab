# GridOps Air-Gap Lab — Chaîne DevSecOps & Kubernetes

PoC d'une usine logicielle DevSecOps 100 % locale et isolée, inspirée des contraintes industrielles (**Air-Gapped**, **Evergreen**, **Hardening Kubernetes**).

## Architecture globale

```mermaid
flowchart LR
    Dev[Développeur] -->|git push| Gitea[Gitea :3000]
    Gitea -->|Checkout SCM| Jenkins[Jenkins CI :8080]
    Jenkins -->|1. Build + Pytest| Docker[Docker Engine]
    Jenkins -->|2. Scan CRITICAL| Trivy[Trivy Shift-Left]
    Trivy -->|3. Push Image| NexusDocker[Nexus Docker :8082]
    Jenkins -->|4. Helm Package + Push| NexusHelm[Nexus Helm :8081]
    NexusDocker -->|Pull via Secret| K8s[Cluster Kind K8s]
    NexusHelm -->|helm upgrade --install| K8s
    K8s --> NS1[Namespace grid-test]
    K8s --> NS2[Namespace grid-prod]
```

## Stack technique

| Brique | Outil | Rôle |
| :--- | :--- | :--- |
| **Forge Git** | Gitea | Dépôt Git léger, 100 % offline |
| **CI/CD** | Jenkins | Build, tests unitaires, scan sécurité, push artefacts |
| **Sécurité (Shift-Left)** | Trivy | Blocage du pipeline si faille `CRITICAL` (`--exit-code 1`) |
| **Registry privé** | Sonatype Nexus 3 | Stockage images Docker (`:8082`) et Charts Helm (`:8081`) |
| **Packaging K8s** | Helm 3 | Templating, surcharge par environnement (`values-test/prod`), rollback |
| **Orchestration** | Kubernetes (Kind) | Déploiement isolé par namespaces + `NetworkPolicy` Zero-Trust |

## Mesures de Hardening appliquées

* **Conteneur (`app/Dockerfile`) :** Build multi-stage, utilisateur non-root `10001` sans shell (`/sbin/nologin`).
* **Pod (`deployment.yaml`) :** `runAsNonRoot: true`, `readOnlyRootFilesystem: true`, `allowPrivilegeEscalation: false`, `capabilities: drop ALL`, `automountServiceAccountToken: false`.
* **Disponibilité (Evergreen) :** `RollingUpdate` avec `maxUnavailable: 0` et `maxSurge: 1`, `livenessProbe` et `readinessProbe` sur `/health`.
* **Réseau (Zero-Trust) :** `NetworkPolicy` limitant l'Ingress au port `8000` et bloquant tout l'Egress (`egress: []`).

## Évolutions envisagées pour la production

* **HTTPS / PKI interne :** Remplacement du registry HTTP local par Nexus en HTTPS avec certificats injectés dans `containerd`.
* **Gestion des secrets :** Remplacement des Secrets K8s natifs (Base64) par **HashiCorp Vault** (secrets dynamiques + TTL).
* **Build sans privilèges :** Remplacement de `docker.sock` en `root` par **Kaniko** ou **Buildah** (rootless).
* **GitOps :** Passage d'un modèle Push (Jenkins) à un modèle Pull avec **ArgoCD**.