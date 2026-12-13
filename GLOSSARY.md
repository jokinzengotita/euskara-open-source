# Working glossary — EN / ES / EU

Adapted from the project's batch 6 working glossary. Entries are provisional guidance, not official terminology or proof of dictionary consultation. Upstream conventions and Jokin's final linguistic decisions take precedence. Existing project-specific examples remain illustrative; unresolved terms are marked as such.

## 1. Criterios de estilo

### Castellano (es-ES)
- Castellano de España. Tuteo cuando la interfaz se dirige al usuario («Introduce», «Selecciona», «Déjalo vacío»). Nunca usted.
- Botones, acciones y servicios: infinitivo («Guardar», «Añadir instancia», «Bloquear IP»).
- Nombres de entidades y etiquetas: sintagma nominal breve, en mayúscula solo la inicial («Uso de CPU», «Última copia de seguridad»). Sin mayúsculas de estilo inglés.
- Comportamiento de un dispositivo, sistema o integración: tercera persona («La integración consulta…», «Se ignora cualquier cadena de consulta»).
- Errores de algo que acaba de ocurrir: pretérito perfecto («No se ha podido conectar», «Se ha rechazado el token»).
- reiniciar = restart · restablecer = reset · apagar = turn off / shut down · recargar = reload · actualizar = update/refresh.
- Evita anglicismos innecesarios y calcos («realizar», «por favor», gerundios de posterioridad, «en orden a»).
- «e.g.» → «p. ej.». Decimales en prosa con coma (0,5 °C); NO toques valores técnicos (IP, versiones, duraciones tipo 30m/168h, valores que el usuario teclea, código).
- Unidades y símbolos tal cual (s, min, h, %, °C, kWh, lm, lx, W). Mantén las comillas del original (rectas "…" si el original usa rectas).

### Euskera (euskara batua)
- Batua normativo, natural, sin hika. Tratamiento «zu».
- Botones y acciones: aditzoina/agintera («Gorde», «Gehitu instantzia», «Blokeatu IPa», «Berrabiarazi»).
- Entidades y etiquetas: sintagma nominal breve, solo la inicial en mayúscula («CPU erabilera», «Azken babeskopia»).
- Descripciones del sistema: tercera persona («Integrazioak … irakurtzen ditu»).
- Errores: frase completa con aditza («Ezin izan da konektatu», «Tokena baztertu da»).
- Orden natural vasco: aditza al final, adjetivo tras el nombre, genitivo delante. Evita calcos de «de», «que», «para» y nominalizaciones en -tze innecesarias.
- Número + nombre sin plural: «{n} gela», «3 ordu», «duela {n} min».
- Placeholders: no pegues sufijos de caso a `{x}` ({name}ek, {host}era…). Reformula con un nombre núcleo declinable: «{name} instantzia ez dago kargatuta», «{host} ostalarira egindako bidalketak». Si es imposible, déjalo como duda.
- Nombres de producto/marca: sin traducir; si hay que declinarlos, con guion: «Home Assistant-en», «CrowdSec-ek», «Uptime Kuma-n», «AdGuard Home-ra», «Docker-en». Siglas pronunciadas: sufijo directo: «URLa», «APIa», «IPa», «CPUaren», «LAPIak».
- «e.g.» → «adib.». Decimales en prosa con coma; valores técnicos intactos (como en castellano).
- Sí/No → Bai/Ez. Activado/Desactivado → Aktibatuta/Desaktibatuta (o Piztuta/Itzalita para dispositivos).
- Evita neologismos inventados: si existe préstamo técnico consolidado (kluster, nodo, tokena, script, snapshot…) úsalo.

## 2. Integridad (obligatoria)

`QUALITY.md` defines the canonical technical acceptance checks. The following are practical translation examples; upstream format rules take precedence.
- Copia exactos: `{placeholders}` (todas sus repeticiones), `código entre comillas invertidas`, URLs, rutas (`/nodes`, `…/api/push/TOKEN`), comandos (`cscli …`), etiquetas HTML, `**negritas**`, saltos de línea `\n` (mismo número), espacios iniciales/finales, unidades, nombres de productos/protocolos.
- El contenido de las comillas invertidas no se traduce (excepción: fórmula de la guía de Circadian, ver su sección).
- No añadas ni quites frases ni información. No modifiques el inglés ni el castellano existente fuera del alcance expresamente aprobado.
- Si una cadena debe quedar igual (p. ej. «URL», «OK», «Turbo», «CrowdSec»), rellénala igualmente con ese texto.
- Etiquetas de menús de Home Assistant: usa los nombres de la interfaz localizada (ES «Ajustes > Dispositivos y servicios», EU «Ezarpenak > Gailuak eta zerbitzuak»).

## 3. Glosario común

| EN | ES | EU |
|---|---|---|
| Home Assistant, Assist | Home Assistant, Assist | Home Assistant, Assist |
| device | dispositivo | gailu |
| entity | entidad | entitate |
| integration | integración | integrazio |
| automation | automatización | automatizazio |
| script | script | script (scripta) |
| helper | ayudante | laguntzaile |
| blueprint | plano | blueprint (duda: planoa) |
| dashboard | panel | aginte-panel |
| card / editor | tarjeta / editor | txartel / editore |
| area / floor (HA) | área / planta | eremu / solairu |
| room | habitación (Roborock, Roomstat) · estancia (Circadian, ya existente) | gela |
| zone | zona | zona |
| sensor / binary sensor | sensor / sensor binario | sentsore / sentsore bitar |
| switch / button / select / number | interruptor / botón / selector / número | etengailu / botoi / hautatzaile / zenbaki |
| state, status | estado | egoera |
| attribute | atributo | atributu |
| options / settings | opciones / ajustes | aukerak / ezarpenak |
| configure / reconfigure | configurar / reconfigurar | konfiguratu / berriro konfiguratu |
| config entry / subentry | entrada de configuración / subentrada | konfigurazio-sarrera / azpisarrera |
| re-authenticate | volver a autenticar | berriro autentifikatu |
| Re-authentication successful | La reautenticación se ha realizado correctamente | Berriro autentifikatu da |
| credentials | credenciales | kredentzialak |
| username / password | nombre de usuario / contraseña | erabiltzaile-izena / pasahitza |
| host / port | host / puerto | ostalari / ataka |
| hostname | nombre de host | ostalari-izena |
| IP address | dirección IP | IP helbide |
| token / API token / API key | token / token de API / clave de API | token / API token / API gako |
| certificate / self-signed | certificado / autofirmado | ziurtagiri / autosinatu |
| Verify SSL/TLS certificate | Verificar el certificado SSL/TLS | Egiaztatu SSL/TLS ziurtagiria |
| Failed to connect / Cannot connect | No se ha podido conectar | Ezin izan da konektatu |
| Invalid authentication / credentials | Autenticación no válida / Credenciales no válidas | Autentifikazio baliogabea / Kredentzial baliogabeak |
| Unexpected error | Error inesperado | Ustekabeko errorea |
| already configured | ya está configurado | dagoeneko konfiguratuta dago |
| unknown / unavailable / available | desconocido / no disponible / disponible | ezezaguna / ez dago erabilgarri / erabilgarri |
| online / offline | en línea / sin conexión | linean / lineaz kanpo |
| connected / reachable | conectado / accesible | konektatuta / eskuragarri |
| running | en ejecución | martxan (tareas: exekutatzen) |
| stopped | detenido | geldituta |
| failed (state) | fallido | huts egin du / huts egindako |
| enable / disable | habilitar / deshabilitar (entidades); activar / desactivar (funciones) | gaitu / desgaitu |
| turn on / turn off | encender / apagar | piztu / itzali |
| restart / reset / reload | reiniciar / restablecer / recargar | berrabiarazi / berrezarri / birkargatu |
| refresh / update (v) | actualizar | freskatu / eguneratu |
| update (n, software) | actualización | eguneratze |
| poll / polling interval | sondear / intervalo de sondeo | galdetu / galdeketa-tarte |
| refresh interval / scan interval | intervalo de actualización | eguneratze-tarte |
| interval | intervalo | tarte |
| timeout | tiempo de espera | denbora-muga |
| threshold | umbral | atalase |
| delay | retardo (Circadian: tiempo de espera, existente) | atzerapen |
| log | registro | erregistro |
| request / query | solicitud / consulta | eskaera / kontsulta |
| schedule | programación | programazio (ordutegi si es horario de HA) |
| backup | copia de seguridad | babeskopia |
| snapshot | instantánea | snapshot (duda: «egoera-argazki») |
| node / cluster | nodo / clúster | nodo / kluster |
| virtual machine / container (LXC) | máquina virtual / contenedor | makina birtual / edukiontzi |
| guest (Proxmox) | invitado | gonbidatu |
| storage / datastore | almacenamiento / almacén de datos | biltegiratze / datu-biltegi |
| disk / memory / swap / load | disco / memoria / swap / carga | disko / memoria / swap / karga |
| usage / used / free | uso / usado / libre | erabilera / erabilita / libre |
| garbage collection | recolección de basura | zabor-bilketa |
| deduplication | deduplicación | desbikoizketa |
| task | tarea | ataza |
| image / volume / network / registry | imagen / volumen / red / registro | irudi / bolumen / sare / erregistro |
| stack | stack | stack |
| tag / digest | etiqueta / digest | etiketa / digest |
| deploy / build | desplegar / compilar (build) | hedatu / eraiki |
| prune | limpiar | garbitu |
| dangling image | imagen huérfana | irudi umezurtz |
| vulnerability / scan | vulnerabilidad / análisis | ahultasun / eskaneatze |
| environment | entorno | ingurune |
| health | estado de salud | osasun-egoera |
| event | evento | gertaera |
| filtering / filter | filtrado / filtro | iragazketa / iragazki |
| parental control | control parental | guraso-kontrol |
| safe browsing / safe search | navegación segura / búsqueda segura | nabigazio segurua / bilaketa segurua |
| block / unblock / blocked | bloquear / desbloquear / bloqueado | blokeatu / desblokeatu / blokeatuta |
| client (AdGuard) | cliente | bezero |
| ban / unban (CrowdSec) | bloquear / desbloquear; ban = bloqueo | blokeatu / desblokeatu; ban = blokeo |
| decision | decisión | erabaki |
| alert | alerta | alerta |
| bouncer | bouncer | bouncer |
| scenario | escenario | eszenatoki |
| attacker | atacante | erasotzaile |
| metrics / endpoint | métricas / punto de conexión | metrikak / amaiera-puntu |
| bucket (CrowdSec) | bucket | bucket |
| parse error | error de análisis | analisi-errore |
| monitor (Uptime Kuma) | monitor | monitore |
| push (Uptime Kuma) | push (URL de push, «envío» como acción) | push (push URLa, «bidalketa» como acción) |
| heartbeat | latido | taupada |
| latency / uptime | latencia / disponibilidad | latentzia / erabilgarritasun |
| STT / TTS / wake word | STT / TTS / palabra de activación | STT / TTS / aktibatze-hitz |
| voice assistant / pipeline | asistente de voz / asistente | ahots-laguntzaile / laguntzaile |
| camera / media player | cámara / reproductor multimedia | kamera / multimedia-erreproduzigailu |
| stream | transmisión | transmisio |
| energy / power | energía / potencia | energia / potentzia |
| consumption / production | consumo / producción | kontsumo / ekoizpen |
| grid | red eléctrica (en HA: red) | sare elektriko (HA: sarea) |
| flow | flujo | fluxu |
| node / link (Sankey) | nodo / enlace | nodo / lotura |
| section | sección | atal |
| child / parent | hijo / padre | ume / guraso |
| carbon intensity | intensidad de carbono | karbono-intentsitate |
| unit / decimals / currency | unidad / decimales / moneda | unitate / hamartar / moneta |
| heating / heat-up / preheat | calefacción / calentamiento / precalentamiento | berokuntza / berotze / aurreberotze |
| boiler / hot water / cylinder | caldera / agua caliente / acumulador | galdara / ur bero / ur beroko depositu |
| radiator / radiator thermostat | radiador / termostato de radiador | erradiadore / erradiadore-termostato |
| TRV / valve | válvula termostática / válvula | balbula termostatiko / balbula |
| target temperature / setpoint | temperatura objetivo / consigna | xede-tenperatura / kontsigna |
| hysteresis / calibration / offset | histéresis / calibración / compensación | histeresi / kalibrazio / konpentsazio (fórmula: desplazamendu) |
| window open detection | detección de ventana abierta | leiho irekiaren detekzio |
| presence / away / arrival | presencia / fuera de casa / llegada | presentzia / kanpoan / iritsiera |
| boost | boost (duda) | boost (duda) |
| auto-tune | autoajuste | doikuntza automatiko |
| lamp / light | lámpara / luz | lanpara / argi |
| brightness / colour temperature | brillo / temperatura de color | distira / kolore-tenperatura |
| bedtime / household | hora de dormir / hogar | oheratzeko ordu / etxe(ko) |
| daylight / lumens / lux | luz natural / lúmenes / lux | eguneko argi / lumen / lux |
| melanopic EDI | EDI melanópica | EDI melanopiko |
| layer / profile / scene | capa / perfil / escena | geruza / profil / eszena |
| motion / occupancy | movimiento / ocupación | mugimendu / okupazio |
| vacuum (robot) / vacuuming | robot aspirador / aspirado | robot xurgagailu / xurgatze |
| mop / mopping | mopa / fregado | mopa / fregatze |
| dock / charging dock | base / base de carga | oinarri / karga-oinarri |
| suction power / water flow | potencia de succión / caudal de agua | xurgatze-potentzia / ur-emari |
| water tank / dust bin | depósito de agua / depósito de polvo | ur-depositu / hauts-depositu |
| main brush / side brush / filter | cepillo principal / lateral / filtro | eskuila nagusi / alboko eskuila / iragazki |
| consumables | consumibles | kontsumigarri |
| map / segment / route | mapa / segmento / ruta | mapa / segmentu / ibilbide |
| child lock / do not disturb | bloqueo infantil / no molestar | haur-blokeo / ez molestatu |
