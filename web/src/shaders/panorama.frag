uniform sampler2D uFrom;
uniform sampler2D uTo;
uniform float uShiftFrom;
uniform float uShiftTo;
uniform float uProgress;
uniform float uSharpen;
varying vec3 vDirection;

const float PI = 3.141592653589793;

vec2 coordinates(float yaw, float pitch, float shift) {
    return vec2((yaw + shift) / (2.0 * PI) + 0.5, pitch / PI + 0.5);
}

// Máscara de desenfoque: resta un promedio de los vecinos para recuperar bordes
// que la panorámica pierde al ampliarse en pantalla.
vec4 sharp(sampler2D map, vec2 uv) {
    vec4 center = texture2D(map, uv);
    if (uSharpen <= 0.0) return center;
    vec2 texel = 1.0 / vec2(textureSize(map, 0));
    vec4 around = texture2D(map, uv + vec2(texel.x, 0.0))
        + texture2D(map, uv - vec2(texel.x, 0.0))
        + texture2D(map, uv + vec2(0.0, texel.y))
        + texture2D(map, uv - vec2(0.0, texel.y));
    return clamp(center + (center - around * 0.25) * uSharpen, 0.0, 1.0);
}

void main() {
    vec3 direction = normalize(vDirection);
    float yaw = atan(direction.x, -direction.z);
    float pitch = asin(clamp(direction.y, -1.0, 1.0));
    vec4 previous = sharp(uFrom, coordinates(yaw, pitch, uShiftFrom));
    vec4 next = uProgress > 0.0 ? sharp(uTo, coordinates(yaw, pitch, uShiftTo)) : previous;
    gl_FragColor = mix(previous, next, uProgress);
    #include <colorspace_fragment>
}
