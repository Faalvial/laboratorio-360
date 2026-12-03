import * as THREE from '../vendor/three.module.min.js';
import { SoftwareView } from './software-view.js';
import { PuntosDeInteres, modeloUrl } from './fichas.js';
import { Minimapa } from './minimapa.js';
import { ModeloEnSuLugar } from './en-su-lugar.js';
import {
  START, stations, yawAt, pitchAt, nearestAngle, arrivalX, PANORAMAS_8K,
} from './stations.js';

const view = document.querySelector('#view');
const notice = document.querySelector('#notice');
const locationLabel = document.querySelector('#location');
const stationList = document.querySelector('#stations');
const toggle = document.querySelector('#station-toggle');
const fullscreen = document.querySelector('#fullscreen');
const stationButtons = new Map();
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');

function setNotice(message = '', error = false) {
  notice.hidden = !message;
  notice.textContent = message;
  notice.dataset.error = String(error);
}

function assetUrl(directory, file) {
  return new URL('../assets/' + directory + '/' + file, import.meta.url).href;
}

async function readShader(file) {
  const response = await fetch(new URL('./shaders/' + file, import.meta.url));
  if (!response.ok) throw new Error('No se pudo cargar ' + file);
  return response.text();
}

class PanoramaStore {
  constructor(maxTextureSize = 4096) {
    // id -> Promise<Texture>. Guardar la promesa evita descargar dos veces la misma estación
    // cuando una precarga y un clic llegan al mismo tiempo.
    this.cache = new Map();
    // Las texturas de 8192 × 4096 ocupan unos 128 MB cada una: se guardan menos.
    this.hd = maxTextureSize >= 8192 && !matchMedia('(pointer: coarse)').matches;
    this.limit = this.hd && PANORAMAS_8K.length ? 3 : 5;
  }

  url(id, hd = this.hd) {
    const file = stations[id].image + '_360_sin_personas.webp';
    return hd && PANORAMAS_8K.includes(id)
      ? assetUrl('panoramas_8k', file)
      : assetUrl('panoramas', file);
  }

  // La imagen se decodifica con createImageBitmap, fuera del hilo principal, para que el
  // visor no se congele mientras llega la siguiente estación.
  async load(url) {
    const response = await fetch(url);
    if (!response.ok) throw new Error('No se pudo descargar ' + url);
    const blob = await response.blob();
    const image = await createImageBitmap(blob, { imageOrientation: 'flipY' });
    const texture = new THREE.Texture(image);
    texture.flipY = false;
    texture.colorSpace = THREE.SRGBColorSpace;
    texture.wrapS = THREE.RepeatWrapping;
    texture.generateMipmaps = false;
    texture.minFilter = THREE.LinearFilter;
    texture.needsUpdate = true;
    return texture;
  }

  get(id) {
    const cached = this.cache.get(id);
    if (cached) {
      this.cache.delete(id);
      this.cache.set(id, cached);
      return cached;
    }
    const promise = this.load(this.url(id)).catch(error => {
      if (!this.url(id).includes('panoramas_8k')) throw error;
      console.warn('Sin panorámica de 8192 px para ' + id + '; se usa la de 4096 px.');
      return this.load(this.url(id, false));
    });
    promise.catch(() => this.cache.delete(id));
    this.cache.set(id, promise);
    return promise;
  }

  isReady(id) {
    return this.cache.get(id)?.ready === true;
  }

  // Descarga en segundo plano las estaciones vecinas, una a la vez.
  async prefetch(ids, renderer) {
    for (const id of ids) {
      if (this.cache.has(id)) continue;
      try {
        const promise = this.get(id);
        const texture = await promise;
        renderer.initTexture(texture);
        promise.ready = true;
      } catch (error) {
        console.warn(error);
      }
    }
  }

  trim(keep) {
    for (const [id, promise] of this.cache) {
      if (this.cache.size <= this.limit) break;
      if (keep.includes(id)) continue;
      this.cache.delete(id);
      promise.then(texture => {
        texture.dispose();
        texture.image?.close?.();
      }, () => {});
    }
  }
}

const FLOOR_Y = -1.55;
// Realce de bordes en el shader (0 lo desactiva) y acercamiento máximo con la rueda.
const SHARPEN = 0.6;
const MIN_FOV = 42;
const PITCH_LIMIT = THREE.MathUtils.degToRad(84);

function direction(yaw, pitch) {
  const horizontal = Math.cos(pitch);
  return new THREE.Vector3(
    Math.sin(yaw) * horizontal, Math.sin(pitch), -Math.cos(yaw) * horizontal,
  );
}

class FloorLinks {
  constructor(scene) {
    this.group = new THREE.Group();
    scene.add(this.group);
    this.raycaster = new THREE.Raycaster();
    this.pointer = new THREE.Vector2();
    this.floor = new THREE.Plane(new THREE.Vector3(0, 1, 0), -FLOOR_Y);
    this.hitPoint = new THREE.Vector3();

    this.disc = new THREE.CircleGeometry(1, 44).rotateX(-Math.PI / 2);
    this.ring = new THREE.RingGeometry(0.84, 1, 44).rotateX(-Math.PI / 2);
    const shape = new THREE.Shape();
    shape.moveTo(-0.19, -0.53);
    shape.lineTo(0.19, -0.53);
    shape.lineTo(0.19, 0.04);
    shape.lineTo(0.41, 0.04);
    shape.lineTo(0, 0.63);
    shape.lineTo(-0.41, 0.04);
    shape.lineTo(-0.19, 0.04);
    shape.closePath();
    this.arrow = new THREE.ShapeGeometry(shape).rotateX(-Math.PI / 2);
    this.discMaterial = new THREE.MeshBasicMaterial({
      color: 0x0e100f, opacity: 0.82, transparent: true, depthWrite: false,
    });
    this.ringMaterial = new THREE.MeshBasicMaterial({ color: 0xffffff });
    this.arrowMaterial = new THREE.MeshBasicMaterial({ color: 0xffffff });
    this.hoverMaterial = new THREE.MeshBasicMaterial({ color: 0xff9aa8 });
    this.hovered = null;
    // Rótulo con el nombre del destino sobre cada flecha, como en los recorridos de museo.
    this.capa = document.createElement('div');
    this.capa.className = 'flecha-rotulos';
    this.capa.setAttribute('aria-hidden', 'true');
    view.append(this.capa);
    this.proyectado = new THREE.Vector3();
  }

  setLinks(links, shift) {
    this.hover(null);
    this.group.clear();
    this.capa.replaceChildren();
    for (const link of links) {
      const [x, y] = link.floor;
      const yaw = yawAt(x) - shift;
      const ray = direction(yaw, pitchAt(y));
      const marker = new THREE.Group();
      marker.position.copy(ray.multiplyScalar(FLOOR_Y / ray.y));
      marker.rotation.y = -yaw;
      marker.scale.setScalar(THREE.MathUtils.clamp(
        Math.hypot(marker.position.x, marker.position.z) * 0.13, 0.24, 0.50,
      ));
      const disc = new THREE.Mesh(this.disc, this.discMaterial);
      const ring = new THREE.Mesh(this.ring, this.ringMaterial);
      const arrow = new THREE.Mesh(this.arrow, this.arrowMaterial);
      disc.renderOrder = 1;
      ring.position.y = 0.01;
      arrow.position.y = 0.015;
      const rotulo = document.createElement('span');
      rotulo.className = 'flecha-rotulo';
      rotulo.textContent = stations[link.to].name;
      this.capa.append(rotulo);
      marker.userData = { link, arrow, rotulo };
      marker.add(disc, ring, arrow);
      // El disco oscuro y translúcido se dibuja primero, debajo del anillo y la flecha.
      ring.material.depthTest = false;
      arrow.material.depthTest = false;
      ring.renderOrder = 2;
      arrow.renderOrder = 3;
      this.group.add(marker);
    }
    this.group.updateMatrixWorld(true);
  }

  pick(event, camera) {
    if (!this.group.visible) return null;
    const rectangle = view.getBoundingClientRect();
    const x = (event.clientX - rectangle.left) / rectangle.width;
    const y = (event.clientY - rectangle.top) / rectangle.height;
    this.pointer.set(x * 2 - 1, 1 - y * 2);
    this.raycaster.setFromCamera(this.pointer, camera);
    const hit = this.raycaster.ray.intersectPlane(this.floor, this.hitPoint);
    if (!hit) return null;
    return this.group.children.find(marker => (
      marker.position.distanceToSquared(hit) <= marker.scale.x ** 2
    )) ?? null;
  }

  hover(marker, event) {
    if (marker !== this.hovered) {
      if (this.hovered) this.hovered.userData.arrow.material = this.arrowMaterial;
      if (marker) marker.userData.arrow.material = this.hoverMaterial;
      this.hovered = marker;
    }
    for (const otro of this.group.children) {
      otro.userData.rotulo.classList.toggle('activo', otro === marker);
    }
    if (view.dataset.cursor !== 'dragging') view.dataset.cursor = marker ? 'link' : '';
  }

  // Coloca cada rótulo justo encima de su flecha en la pantalla.
  colocarRotulos(camera, ancho, alto) {
    this.capa.hidden = !this.group.visible;
    if (!this.group.visible) return;
    for (const marker of this.group.children) {
      const { rotulo } = marker.userData;
      const p = this.proyectado.copy(marker.position);
      p.y += marker.scale.x * 0.9;
      p.project(camera);
      const visible = p.z < 1 && Math.abs(p.x) < 1.2 && Math.abs(p.y) < 1.2;
      rotulo.hidden = !visible;
      if (visible) {
        rotulo.style.transform =
          `translate(${((p.x + 1) / 2 * ancho).toFixed(1)}px, ${((1 - p.y) / 2 * alto).toFixed(1)}px) translate(-50%, -100%)`;
      }
    }
  }
}

async function startTour() {
  const [vertexShader, fragmentShader] = await Promise.all([
    readShader('panorama.vert'),
    readShader('panorama.frag'),
  ]);
  const camera = new THREE.PerspectiveCamera(66, 1, 0.05, 110);
  const scene = new THREE.Scene();
  const uniforms = {
    uFrom: { value: null },
    uTo: { value: null },
    uShiftFrom: { value: 0 },
    uShiftTo: { value: 0 },
    uProgress: { value: 0 },
    uSharpen: { value: SHARPEN },
  };
  const sphere = new THREE.Mesh(
    new THREE.SphereGeometry(55, 64, 32),
    new THREE.ShaderMaterial({ vertexShader, fragmentShader, uniforms, side: THREE.BackSide, depthWrite: false }),
  );
  scene.add(sphere);
  sphere.visible = false;

  const links = new FloorLinks(scene);
  const enSuLugar = new ModeloEnSuLugar(scene, () => requestDraw());
  const puntos = new PuntosDeInteres(document.querySelector('#puntos'), {
    alAbrir: () => links.hover(null),
    verEnSuLugar: (punto, datos) => mostrarEnSuLugar(punto, datos),
  });
  const minimapa = new Minimapa(document.querySelector('#minimapa'), stations, id => travel(id));
  // Las capas de las flechas se dibujan juntas, encima de la panorámica.
  links.discMaterial.transparent = true;
  links.ringMaterial.transparent = true;
  links.hoverMaterial.transparent = true;
  links.arrowMaterial.transparent = true;
  links.hoverMaterial.depthTest = false;
  links.ringMaterial.depthWrite = false;
  links.arrowMaterial.depthWrite = false;
  links.hoverMaterial.depthWrite = false;
  const canvas = document.createElement('canvas');
  const options = { antialias: true, powerPreference: 'low-power' };
  const context = canvas.getContext('webgl2', options);
  const renderer = context
    ? new THREE.WebGLRenderer({ canvas, context, ...options })
    : new SoftwareView(uniforms, links);
  if (context) {
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.outputColorSpace = THREE.SRGBColorSpace;
  }
  renderer.domElement.setAttribute('aria-hidden', 'true');
  view.prepend(renderer.domElement);

  const textures = new PanoramaStore(context ? renderer.capabilities.maxTextureSize : 4096);
  let activeId = START;
  let activeShift = 0;
  let busy = true;
  let dragged = null;
  let yaw = yawAt(stations[START].home[0]);
  let pitch = pitchAt(stations[START].home[1]);
  let fov = 66;
  let drawRequested = false;

  function draw() {
    drawRequested = false;
    camera.fov = fov;
    camera.updateProjectionMatrix();
    camera.lookAt(direction(yaw, pitch));
    camera.updateMatrixWorld();
    renderer.render(scene, camera);
    puntos.update(camera, view.clientWidth, view.clientHeight);
    links.colocarRotulos(camera, view.clientWidth, view.clientHeight);
    const fovHorizontal = 2 * Math.atan(Math.tan(THREE.MathUtils.degToRad(fov) / 2) * camera.aspect);
    minimapa.actualizar(activeId, yaw + activeShift, THREE.MathUtils.radToDeg(fovHorizontal));
  }

  async function mostrarEnSuLugar(punto, datos) {
    if (busy) return;
    if (!context) {
      setNotice('Este navegador no puede mostrar modelos dentro de la panorámica.', true);
      return;
    }
    busy = true;
    setNotice('Colocando ' + datos.nombre.toLowerCase() + '…');
    try {
      const vista = await enSuLugar.mostrar(punto, datos, modeloUrl(datos.archivo), activeShift);
      setNotice();
      const from = [yaw, pitch, fov];
      const target = [nearestAngle(yaw, vista.yaw), THREE.MathUtils.clamp(vista.pitch, -0.6, 0.3), defaultFov()];
      await animate(520, t => {
        [yaw, pitch, fov] = from.map((value, i) => THREE.MathUtils.lerp(value, target[i], t));
      });
      document.querySelector('#en-su-lugar [data-accion="quitar"]').focus();
    } catch (error) {
      console.error(error);
      setNotice('No se pudo colocar el modelo.', true);
    } finally {
      busy = false;
    }
  }

  function requestDraw() {
    if (drawRequested) return;
    drawRequested = true;
    requestAnimationFrame(draw);
  }

  function animate(duration, step) {
    if (reducedMotion.matches) {
      step(1);
      requestDraw();
      return Promise.resolve();
    }
    return new Promise(resolve => {
      let start;
      function frame(now) {
        start ??= now;
        const t = Math.min((now - start) / duration, 1);
        step(t * t * (3 - 2 * t));
        requestDraw();
        if (t < 1) requestAnimationFrame(frame);
        else resolve();
      }
      requestAnimationFrame(frame);
    });
  }

  function markStation() {
    locationLabel.textContent = stations[activeId].name;
    toggle.querySelector('.selector-nombre').textContent = stations[activeId].name;
    for (const [id, button] of stationButtons) {
      if (id === activeId) button.setAttribute('aria-current', 'true');
      else button.removeAttribute('aria-current');
    }
  }

  async function travel(id, link) {
    if (busy || id === activeId) return;
    busy = true;
    links.hover(null);
    links.group.visible = false;
    puntos.setVisible(false);
    enSuLugar.quitar(false);
    requestDraw();
    // El aviso solo aparece si la estación no estaba precargada y tarda en llegar.
    const noticeTimer = setTimeout(() => {
      setNotice('Cargando ' + stations[id].name.toLowerCase() + '…');
    }, 180);

    try {
      const nextTexture = await textures.get(id);
      if (!textures.isReady(id)) renderer.initTexture(nextTexture);
      clearTimeout(noticeTimer);
      const target = stations[id];
      const fromFov = fov;
      // Al seguir una flecha se mira en el sentido del avance; desde el selector o el plano, al encuadre inicial.
      const endYaw = link ? nearestAngle(yaw, yawAt(link.floor[0]) - activeShift) : yaw;
      const facing = yawAt(link ? arrivalX(activeId, id) : target.home[0]);
      const ahead = target.links.find(next => (
        Math.abs(nearestAngle(facing, yawAt(next.floor[0])) - facing) < 0.32
      ));
      const endPitch = ahead
        ? Math.min(pitchAt(target.home[1]), pitchAt(ahead.floor[1]) + 0.25)
        : pitchAt(target.home[1]);
      const newShift = nearestAngle(0, facing - endYaw);
      uniforms.uTo.value = nextTexture;
      uniforms.uShiftTo.value = newShift;
      setNotice();

      if (link) {
        // 1. Si la flecha está de costado, primero se gira hacia ella.
        const turn = Math.abs(endYaw - yaw);
        if (turn > 0.3) {
          const startYaw = yaw;
          const startPitch = pitch;
          const lookPitch = Math.min(0, Math.max(startPitch, pitchAt(link.floor[1]) + 0.45));
          await animate(240 + turn * 150, t => {
            yaw = THREE.MathUtils.lerp(startYaw, endYaw, t);
            pitch = THREE.MathUtils.lerp(startPitch, lookPitch, t);
          });
        }
        // 2. Se avanza: la vista se acerca hacia el frente mientras aparece la siguiente estación.
        yaw = endYaw;
        const startPitch = pitch;
        await animate(900, t => {
          pitch = THREE.MathUtils.lerp(startPitch, endPitch, t);
          fov = fromFov - Math.sin(Math.PI * t) * 13;
          uniforms.uProgress.value = THREE.MathUtils.smoothstep(t, 0.18, 0.82);
        });
      } else {
        const startPitch = pitch;
        await animate(570, t => {
          pitch = THREE.MathUtils.lerp(startPitch, endPitch, t);
          fov = fromFov - Math.sin(Math.PI * t) * 2.5;
          uniforms.uProgress.value = t;
        });
      }

      activeId = id;
      activeShift = newShift;
      uniforms.uFrom.value = nextTexture;
      uniforms.uShiftFrom.value = newShift;
      uniforms.uProgress.value = 0;
      links.setLinks(target.links, newShift);
      puntos.setStation(id, newShift);
      markStation();
      preloadNeighbours();
    } catch (error) {
      console.error(error);
      setNotice('No se pudo cargar esa estación. Selecciónala de nuevo.', true);
    } finally {
      clearTimeout(noticeTimer);
      links.group.visible = !ocultos;
      puntos.setVisible(!ocultos);
      busy = false;
      requestDraw();
    }
  }

  // Tras llegar a una estación se descargan en segundo plano las estaciones a las que llevan
  // sus flechas, así el siguiente paso no espera la descarga ni la decodificación.
  function preloadNeighbours() {
    const neighbours = stations[activeId].links.map(link => link.to);
    textures.trim([activeId, ...neighbours]);
    const room = Math.max(0, textures.limit - 1);
    const run = () => textures.prefetch(neighbours.slice(0, room), renderer);
    if ('requestIdleCallback' in window) requestIdleCallback(run, { timeout: 1200 });
    else setTimeout(run, 300);
  }

  function defaultFov() {
    return view.clientWidth < view.clientHeight ? 73 : 66;
  }

  function resize() {
    const { clientWidth, clientHeight } = view;
    if (!clientWidth || !clientHeight) return;
    camera.aspect = clientWidth / clientHeight;
    renderer.setSize(clientWidth, clientHeight, false);
    requestDraw();
  }

  function center() {
    if (busy) return;
    busy = true;
    links.hover(null);
    const [x, y] = stations[activeId].home;
    const from = [yaw, pitch, fov];
    const target = [nearestAngle(yaw, yawAt(x) - activeShift), pitchAt(y), defaultFov()];
    animate(320, t => {
      [yaw, pitch, fov] = from.map((value, i) => THREE.MathUtils.lerp(value, target[i], t));
    }).finally(() => { busy = false; });
  }

  for (const [id, station] of Object.entries(stations)) {
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'station';
    const img = document.createElement('img');
    img.src = assetUrl('miniaturas', station.image + '.webp');
    img.alt = '';
    img.draggable = false;
    const label = document.createElement('span');
    label.textContent = station.name;
    button.append(img, label);
    button.addEventListener('click', () => {
      abrirLista(false);
      toggle.focus();
      travel(id);
    });
    stationButtons.set(id, button);
    stationList.append(button);
  }

  // Selector de estaciones (abajo a la derecha): la lista se despliega hacia arriba.
  function abrirLista(abrir) {
    stationList.hidden = !abrir;
    toggle.setAttribute('aria-expanded', String(abrir));
  }
  toggle.addEventListener('click', () => {
    abrirLista(stationList.hidden);
    if (!stationList.hidden) stationButtons.get(activeId)?.focus();
  });
  document.querySelector('.selector').addEventListener('keydown', event => {
    if (event.key === 'Escape' && !stationList.hidden) {
      abrirLista(false);
      toggle.focus();
    }
  });
  document.addEventListener('pointerdown', event => {
    if (!stationList.hidden && !event.target.closest('.selector')) abrirLista(false);
  });

  // Plano: visible al inicio en pantallas amplias; plegado en celulares.
  const plano = document.querySelector('#minimapa');
  const planoBoton = document.querySelector('#plano-alternar');
  function mostrarPlano(mostrar) {
    plano.hidden = !mostrar;
    planoBoton.setAttribute('aria-pressed', String(mostrar));
    planoBoton.title = mostrar ? 'Ocultar plano' : 'Mostrar plano';
    planoBoton.setAttribute('aria-label', planoBoton.title);
  }
  mostrarPlano(!matchMedia('(max-width: 720px)').matches);
  planoBoton.addEventListener('click', () => mostrarPlano(plano.hidden));

  // Ojo: oculta flechas y botones para mirar la panorámica limpia.
  let ocultos = false;
  const ojo = document.querySelector('#ocultar-puntos');
  ojo.addEventListener('click', () => {
    ocultos = !ocultos;
    ojo.setAttribute('aria-pressed', String(ocultos));
    ojo.title = ocultos ? 'Mostrar flechas y botones' : 'Ocultar flechas y botones';
    ojo.setAttribute('aria-label', ojo.title);
    links.hover(null);
    if (!busy) {
      links.group.visible = !ocultos;
      puntos.setVisible(!ocultos);
    }
    requestDraw();
  });

  // Ayuda y bienvenida.
  for (const id of ['#ayuda', '#bienvenida']) {
    const dialogo = document.querySelector(id);
    for (const boton of dialogo.querySelectorAll('[data-accion="cerrar"]')) {
      boton.addEventListener('click', () => dialogo.close());
    }
    dialogo.addEventListener('close', () => view.focus({ preventScroll: true }));
  }
  document.querySelector('#ayuda-abrir').addEventListener('click', () => {
    document.querySelector('#ayuda').showModal();
  });

  document.querySelector('#reset').addEventListener('click', center);
  fullscreen.hidden = !document.fullscreenEnabled;
  fullscreen.addEventListener('click', async () => {
    try {
      if (document.fullscreenElement) await document.exitFullscreen();
      else await document.querySelector('.tour').requestFullscreen();
    } catch (error) {
      console.warn(error);
    }
  });
  document.addEventListener('fullscreenchange', () => {
    const label = document.fullscreenElement ? 'Salir de pantalla completa' : 'Pantalla completa';
    fullscreen.setAttribute('aria-label', label);
    fullscreen.title = label;
  });

  view.addEventListener('pointerdown', event => {
    if (busy || !event.isPrimary || event.button !== 0) return;
    view.setPointerCapture(event.pointerId);
    dragged = { pointerId: event.pointerId, startX: event.clientX, startY: event.clientY, yaw, pitch, moved: false };
  });
  view.addEventListener('pointermove', event => {
    if (busy || !event.isPrimary) return;
    if (!dragged) {
      if (event.pointerType === 'mouse') {
        links.hover(links.pick(event, camera), event);
        requestDraw();
      }
      return;
    }
    const dx = event.clientX - dragged.startX;
    const dy = event.clientY - dragged.startY;
    dragged.moved ||= Math.hypot(dx, dy) > 5;
    if (!dragged.moved) return;
    links.hover(null);
    view.dataset.cursor = 'dragging';
    const sensitivity = THREE.MathUtils.degToRad(fov / view.clientHeight);
    yaw = dragged.yaw - dx * sensitivity;
    pitch = THREE.MathUtils.clamp(dragged.pitch + dy * sensitivity, -PITCH_LIMIT, PITCH_LIMIT);
    requestDraw();
  });

  function finishPointer(event, canceled) {
    if (dragged?.pointerId !== event.pointerId) return;
    const select = !canceled && !dragged.moved && !busy;
    dragged = null;
    view.dataset.cursor = '';
    if (select) {
      const marker = links.pick(event, camera);
      if (marker) travel(marker.userData.link.to, marker.userData.link);
    }
  }
  view.addEventListener('pointerup', event => finishPointer(event, false));
  view.addEventListener('pointercancel', event => finishPointer(event, true));
  view.addEventListener('lostpointercapture', event => finishPointer(event, true));
  view.addEventListener('pointerleave', () => {
    links.hover(null);
    requestDraw();
  });

  view.addEventListener('wheel', event => {
    if (event.ctrlKey) return;
    event.preventDefault();
    if (busy) return;
    fov = THREE.MathUtils.clamp(fov + Math.sign(event.deltaY) * 4, MIN_FOV, 92);
    requestDraw();
  }, { passive: false });
  view.addEventListener('keydown', event => {
    const motions = {
      ArrowLeft: [-0.12, 0],
      ArrowRight: [0.12, 0],
      ArrowUp: [0, 0.10],
      ArrowDown: [0, -0.10],
    };
    const motion = motions[event.key];
    if (!motion || busy) return;
    event.preventDefault();
    yaw += motion[0];
    pitch = THREE.MathUtils.clamp(pitch + motion[1], -PITCH_LIMIT, PITCH_LIMIT);
    requestDraw();
  });

  const sizeObserver = new ResizeObserver(resize);
  sizeObserver.observe(view);
  fov = defaultFov();
  resize();
  const first = await textures.get(START);
  uniforms.uFrom.value = first;
  uniforms.uTo.value = first;
  renderer.initTexture(first);
  sphere.visible = true;
  links.setLinks(stations[START].links, activeShift);
  puntos.setStation(START, activeShift);
  markStation();
  setNotice();
  busy = false;
  requestDraw();
  preloadNeighbours();
}

document.querySelector('#bienvenida').showModal();

startTour().catch(error => {
  console.error(error);
  setNotice('No se pudo iniciar el recorrido. Verifica que abriste la carpeta web con el servidor local.', true);
});
