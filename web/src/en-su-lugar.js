import * as THREE from '../vendor/three.module.min.js';
import { yawAt, pitchAt } from './stations.js';

const ALTURA_CAMARA = 1.55;

// Coloca el modelo .glb dentro de la escena 360°, en la dirección y a la distancia del equipo real.
export class ModeloEnSuLugar {
  constructor(scene, redibujar) {
    this.scene = scene;
    this.redibujar = redibujar;
    this.grupo = new THREE.Group();
    this.grupo.visible = false;
    const luces = new THREE.Group();
    luces.add(new THREE.HemisphereLight(0xfffaf0, 0x50544c, 2.4));
    const sol = new THREE.DirectionalLight(0xffffff, 1.6);
    sol.position.set(1, 3, 2);
    luces.add(sol);
    this.grupo.add(luces);
    this.ancla = new THREE.Group();
    this.grupo.add(this.ancla);
    scene.add(this.grupo);

    this.barra = document.querySelector('#en-su-lugar');
    this.nombre = this.barra.querySelector('.esl-nombre');
    this.transparente = this.barra.querySelector('[data-accion="transparente"]');
    this.barra.querySelector('[data-accion="girar-izq"]').addEventListener('click', () => this.girar(-15));
    this.barra.querySelector('[data-accion="girar-der"]').addEventListener('click', () => this.girar(15));
    this.barra.querySelector('[data-accion="quitar"]').addEventListener('click', () => this.quitar());
    this.transparente.addEventListener('click', () => {
      const activo = this.transparente.getAttribute('aria-pressed') !== 'true';
      this.transparente.setAttribute('aria-pressed', String(activo));
      this.opacidad(activo ? 0.5 : 1);
    });
  }

  async cargador() {
    if (!this.loader) {
      const { GLTFLoader } = await import('../vendor/addons/loaders/GLTFLoader.js');
      this.loader = new GLTFLoader();
    }
    return this.loader;
  }

  async mostrar(punto, datos, url, shift) {
    const loader = await this.cargador();
    const gltf = await loader.loadAsync(url);
    const modelo = gltf.scene;
    // Materiales propios para poder cambiar la transparencia sin afectar la ficha.
    modelo.traverse(objeto => {
      if (!objeto.isMesh) return;
      objeto.material = Array.isArray(objeto.material)
        ? objeto.material.map(m => m.clone())
        : objeto.material.clone();
      for (const m of [objeto.material].flat()) m.userData.opacidad = m.opacity;
    });
    this.quitar(false);
    this.modelo = modelo;
    this.ancla.add(modelo);

    const { base, suelo, altura: alturaFija = 0, giro = 0 } = punto.lugar;
    const yaw = yawAt(base[0]) - shift;
    const inclinacionBase = pitchAt(base[1]);
    let distancia;
    let altura;
    if (suelo) {
      distancia = ALTURA_CAMARA / Math.tan(-pitchAt(suelo));
      altura = Math.max(0, ALTURA_CAMARA + distancia * Math.tan(inclinacionBase));
    } else {
      altura = alturaFija;
      distancia = (ALTURA_CAMARA - altura) / Math.tan(-inclinacionBase);
    }
    // El punto marcado es el borde frontal de la base: el origen del modelo está en su centro.
    distancia += (datos.tamano_cm.fondo / 100) / 2;
    this.ancla.position.set(
      Math.sin(yaw) * distancia, -ALTURA_CAMARA + altura, -Math.cos(yaw) * distancia,
    );
    this.giroBase = -yaw + THREE.MathUtils.degToRad(giro);
    this.giroExtra = 0;
    this.ancla.rotation.set(0, this.giroBase, 0);

    this.nombre.textContent = datos.nombre;
    this.transparente.setAttribute('aria-pressed', 'false');
    this.barra.hidden = false;
    this.grupo.visible = true;
    this.redibujar();
    return { yaw, pitch: Math.atan2(altura + (datos.tamano_cm.alto / 200) - ALTURA_CAMARA, distancia) };
  }

  girar(grados) {
    if (!this.modelo) return;
    this.giroExtra += THREE.MathUtils.degToRad(grados);
    this.ancla.rotation.y = this.giroBase + this.giroExtra;
    this.redibujar();
  }

  opacidad(valor) {
    this.modelo?.traverse(objeto => {
      if (!objeto.isMesh) return;
      for (const m of [objeto.material].flat()) {
        m.transparent = valor < 1 || m.userData.opacidad < 1;
        m.opacity = m.userData.opacidad * valor;
        m.depthWrite = valor === 1;
        m.needsUpdate = true;
      }
    });
    this.redibujar();
  }

  quitar(redibujar = true) {
    if (this.modelo) {
      this.ancla.remove(this.modelo);
      this.modelo.traverse(objeto => {
        if (!objeto.isMesh) return;
        objeto.geometry.dispose();
        for (const m of [objeto.material].flat()) m.dispose();
      });
      this.modelo = null;
    }
    this.grupo.visible = false;
    this.barra.hidden = true;
    if (redibujar) this.redibujar();
  }

  get activo() {
    return Boolean(this.modelo);
  }
}
