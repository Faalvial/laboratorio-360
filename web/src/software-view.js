import { Vector3 } from '../vendor/three.module.min.js';

const SAMPLE_WIDTH = 2048;
const SAMPLE_HEIGHT = 1024;
const MAX_VIEW_PIXELS = 460_800;
const TURN = Math.PI * 2;

export class SoftwareView {
  constructor(uniforms, links) {
    this.uniforms = uniforms;
    this.links = links;
    this.domElement = document.createElement('canvas');
    this.context = this.domElement.getContext('2d', { alpha: false });
    this.images = new WeakMap();
    this.vertex = new Vector3();
  }

  setSize(width, height) {
    const scale = Math.min(1, Math.sqrt(MAX_VIEW_PIXELS / (width * height)));
    this.domElement.width = Math.max(1, Math.round(width * scale));
    this.domElement.height = Math.max(1, Math.round(height * scale));
    this.frame = this.context.createImageData(this.domElement.width, this.domElement.height);
    this.pixels = new Uint32Array(this.frame.data.buffer);
  }

  initTexture(texture) {
    if (this.images.has(texture)) return;
    const canvas = document.createElement('canvas');
    canvas.width = SAMPLE_WIDTH;
    canvas.height = SAMPLE_HEIGHT;
    const context = canvas.getContext('2d', { willReadFrequently: true });
    if (texture.flipY === false) {
      // La imagen llega invertida (createImageBitmap con flipY): se endereza para muestrear.
      context.setTransform(1, 0, 0, -1, 0, SAMPLE_HEIGHT);
    }
    context.drawImage(texture.image, 0, 0, SAMPLE_WIDTH, SAMPLE_HEIGHT);
    context.setTransform(1, 0, 0, 1, 0, 0);
    const image = context.getImageData(0, 0, SAMPLE_WIDTH, SAMPLE_HEIGHT);
    this.images.set(texture, new Uint32Array(image.data.buffer));
  }

  render(_scene, camera) {
    const { uFrom, uTo, uShiftFrom, uShiftTo, uProgress } = this.uniforms;
    const { width, height } = this.domElement;
    if (!this.frame || !uFrom.value) return;

    const first = this.images.get(uFrom.value);
    const next = this.images.get(uTo.value);
    const shiftFirst = uShiftFrom.value * SAMPLE_WIDTH / TURN;
    const shiftNext = uShiftTo.value * SAMPLE_WIDTH / TURN;
    const blend = uProgress.value;
    const basis = camera.matrixWorld.elements;
    const horizontal = 1 / camera.projectionMatrix.elements[0];
    const vertical = 1 / camera.projectionMatrix.elements[5];
    const xStep = 2 * horizontal / width;
    const yStep = 2 * vertical / height;
    const mask = SAMPLE_WIDTH - 1;

    for (let row = 0, pixel = 0; row < height; row++) {
      const y = vertical - (row + 0.5) * yStep;
      const rowX = y * basis[4] - basis[8];
      const rowY = y * basis[5] - basis[9];
      const rowZ = y * basis[6] - basis[10];
      for (let column = 0; column < width; column++, pixel++) {
        const x = (column + 0.5) * xStep - horizontal;
        const rayX = rowX + x * basis[0];
        const rayY = rowY + x * basis[1];
        const rayZ = rowZ + x * basis[2];
        const u = (Math.atan2(rayX, -rayZ) / TURN + 0.5) * SAMPLE_WIDTH;
        const v = 0.5 - Math.asin(Math.max(-1, Math.min(1, rayY / Math.sqrt(1 + x * x + y * y)))) / Math.PI;
        const texelRow = Math.min(SAMPLE_HEIGHT - 1, Math.floor(v * SAMPLE_HEIGHT)) * SAMPLE_WIDTH;
        const from = first[texelRow + (Math.floor(u + shiftFirst) & mask)];
        this.pixels[pixel] = blend
          ? mixColor(from, next[texelRow + (Math.floor(u + shiftNext) & mask)], blend)
          : from;
      }
    }
    this.context.putImageData(this.frame, 0, 0);
    if (this.links.group.visible) this.drawLinks(camera, width, height);
  }

  drawLinks(camera, width, height) {
    const ctx = this.context;
    const point = this.vertex;
    for (const marker of this.links.group.children) {
      if (point.copy(marker.position).applyMatrix4(camera.matrixWorldInverse).z > -0.4) continue;
      const [disc, , arrow] = marker.children;
      if (this.trace(disc, camera, width, height, 1, 44)) {
        ctx.fillStyle = '#151d18df';
        ctx.strokeStyle = '#ffffff';
        ctx.lineWidth = Math.max(1.5, height * 0.0035);
        ctx.fill();
        ctx.stroke();
      }
      if (this.trace(arrow, camera, width, height, 0, arrow.geometry.attributes.position.count)) {
        ctx.fillStyle = marker === this.links.hovered ? '#ff9aa8' : '#ffffff';
        ctx.fill();
      }
    }
  }

  trace(mesh, camera, width, height, start, count) {
    const vertices = mesh.geometry.attributes.position;
    const point = this.vertex;
    this.context.beginPath();
    for (let index = start; index < start + count; index++) {
      point.fromBufferAttribute(vertices, index).applyMatrix4(mesh.matrixWorld);
      if (point.applyMatrix4(camera.matrixWorldInverse).z > -0.1) return false;
      point.applyMatrix4(camera.projectionMatrix);
      const x = (1 + point.x) * width / 2;
      const y = (1 - point.y) * height / 2;
      if (index === start) this.context.moveTo(x, y);
      else this.context.lineTo(x, y);
    }
    this.context.closePath();
    return true;
  }
}

function mixColor(a, b, progress) {
  const mask = 0xff;
  const first = 1 - progress;
  const channel0 = (a & mask) * first + (b & mask) * progress;
  const channel1 = ((a >>> 8) & mask) * first + ((b >>> 8) & mask) * progress;
  const channel2 = ((a >>> 16) & mask) * first + ((b >>> 16) & mask) * progress;
  return 0xff000000 | (channel2 << 16) | (channel1 << 8) | channel0;
}
