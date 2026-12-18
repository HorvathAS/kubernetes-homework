# Kubernetes házi feladat

Kétrétegű webalkalmazás (Nginx + Python backend + terhelésgenerátor) Helm charttal telepítve a `lu04et` névtérben.

## 1. Alkalmazás áttekintése
Egyszerű demó app statikus Nginx frontenddel, Python API-val (`/api/message`, `/api/info`, `/api/compute`) és egy terhelésgenerátorral, ami számítási kéréseket küld.

## 2. Architektúra
- Nginx frontend (`NodePort` 30180) -> továbbítja az `/api/*` kéréseket a `python-backend` (`ClusterIP` 5000) felé.
- A `python-load-generator` ciklusban hívja az `/api/compute` végpontot.
- ConfigMapekben van az Nginx HTML/konfig és a terhelésgenerátor beállításai.

## 3. Docker image készítése
A `python-app/Dockerfile` alapján épült és felment Docker Hubra (`horvathas/python-homework:1.0`, plusz `2.0` tag).

## 4. Kubernetes telepítés
A `./deploy.sh` szkripttel (`helm/webapp`) ment fel. Az Nginx konfigot közvetlenül a ConfigMap sablonba tettem, a `nodePort` pedig `30180` lett.

## 5. Terhelésgenerálás
A `python-load-generator` `COMPUTE_DURATION=5` beállítással fut, és `status=200` válaszokat logol a backend podokra.

## 6. Erőforrás-kezelés
`kubectl top pods` és `kubectl top nodes` alapján néztem. Terhelés alatt a backend podok kb. 270–470m CPU-ig mentek el.

## 7. HPA
A `python-hpa` (min 2, max 5, 50% CPU cél) 5 replikára skálázta a `python-backend`-et, amikor a CPU 472% / 232% körül járt.

## 8. Hibatűrés
Töröltem egy backend podot és az Nginx podot; a ReplicaSetek maguktól újraindították őket.

## 9. Helm
Teszteltem a `helm history`, upgrade, uninstall és `./deploy.sh` lépéseket. Egy hiba jött elő, a 3. revíziónál SSA `.spec.replicas` konfliktus lett a HPA miatt.

## 10. Teszteredmények
![Klaszterállapot](01-cluster-status-and-top.png)
![API és terheléselosztás](02-api-and-load-balancing.png)
![HPA skálázás](03-hpa-scaling.png)
![Hibatűrés](04-fault-tolerance.png)
![Helm előzmények](05-1-helm-lifecycle.png)
![Helm konfliktus](05-2-helm-lifecycle.png)
![Helm újratelepítés](05-3-helm-lifecycle.png)