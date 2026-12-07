# three.js, as used by 3d.html

`shots.write_page` writes these files into `3d.html`, so the 3D model opens from one file with no network. It checks each
file against the sha256 below (the same table is `shots.VENDOR`) and stops if one differs. Nothing here is executed at build
time: the files are read as text.

- Library: three.js, version 0.187.0 (revision r187), npm package `three@0.187.0`.
- Licence: MIT, copyright 2010-2026 three.js authors. The licence text is `LICENSE` in this folder, copied from the package.
- Downloaded on 2026-12-07.

| File | Source | sha256 |
|---|---|---|
| `three.core.min.js` | https://cdn.jsdelivr.net/npm/three@0.187.0/build/three.core.min.js | `60880f0fd017e6ad08a80c2f0f7015c336ba0a5b6dbdde733b9272ca89eb95e2` |
| `three.module.min.js` | https://cdn.jsdelivr.net/npm/three@0.187.0/build/three.module.min.js | `49bfc58c4097915b4fcf08ed1ee245c0da687f02d35908f38266dbd3d5324ac2` |
| `OrbitControls.js` | `package/examples/jsm/controls/OrbitControls.js` in https://registry.npmjs.org/three/-/three-0.187.0.tgz | `e7fca2fe9e7670a828af9b28084669a5909445b7f36f1f26cee9bf8f2961c32c` |
| `LineSegments2.js` | `package/examples/jsm/lines/LineSegments2.js` in the same tarball | `fcbc20f576e88343cea12131f49b7003d7ab44ede422fcb694e567456022f7a0` |
| `LineSegmentsGeometry.js` | `package/examples/jsm/lines/LineSegmentsGeometry.js` in the same tarball | `471f0a954a0c9c59d3d151392f424142a9164a722802f63b371971378a84a1b1` |
| `LineMaterial.js` | `package/examples/jsm/lines/LineMaterial.js` in the same tarball | `5f4ba22891c54d50a51e8bab6c648399e919e6832c0d03060fbe1ec7c771a93f` |
| `LICENSE` | `package/LICENSE` in the same tarball | `8b378ebe60e2fe500158cb0ac71cb5e8b7d92953c2abcc63a0eb90499653b5bc` |

The npm tarball: sha256 `ff540832ded0cfe919764d24a3d88f3e2a05f23303f876423e4f893841e90728`, npm integrity
`sha512-Qiu7R+Cmh8CstZsY1uJOSWnVlfo7ZtNLV7mF8Jltk3LB3AtDu9cRZlcnRKkAk8Y4z6KKw35z7Y7Urd7jWY8etA==` (it matched the registry's record).

The two `*.min.js` files are jsDelivr's minified copies of the package's `build/three.core.js` and `build/three.module.js`
(the package itself has no minified build). jsDelivr makes them on request with Terser 5.48.0 and says a later request may
give other bytes, so the sha256 above is the record of what is used here. The originals in the tarball:
`build/three.core.js` sha256 `613e370f76638fdef83926642bf256dc9615684922de1ce1f63a8583e5d78578`,
`build/three.module.js` sha256 `104f56145899722094556490d787aae0617cc2fc3382f31df02d724ea1aee341`.

`three.module.min.js` imports `./three.core.js`, and the four add-ons import `three` and each other; the page points these
import lines at in-memory copies (Blob URLs) of the same texts. Nothing else in the files is changed.
