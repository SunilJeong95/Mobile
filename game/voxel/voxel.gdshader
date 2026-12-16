shader_type spatial;
// Vertex colour (sRGB) = voxel colour x baked corner shadow. UV runs 0..1 on every cube face.
render_mode diffuse_lambert_wrap, specular_disabled;

uniform float edge = 0.10;

void fragment() {
	vec2 d = min(UV, 1.0 - UV);
	vec2 w = fwidth(UV);
	// Fade the cube seams out when a cube gets too small on screen, so they never shimmer.
	float seam = 1.0 - smoothstep(0.04, 0.04 + max(w.x, w.y), min(d.x, d.y));
	seam *= 1.0 - smoothstep(0.15, 0.4, max(w.x, w.y));
	vec3 c = COLOR.rgb * (1.0 - edge * seam);
	ALBEDO = pow(c, vec3(2.2));
	ROUGHNESS = 1.0;
}
