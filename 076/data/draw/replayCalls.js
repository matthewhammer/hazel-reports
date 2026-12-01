  function replayCalls(b, n, i0 = 0) {   // (0.0.183: from i0, the tunnels' second pass)
    const P = [new Path2D(), new Path2D(), new Path2D()]; let EG = null;
    for (let i = i0; i < n;) {
      switch (b[i]) {
        case 1: ctx.fillStyle = rgbText(b[i + 1]); i += 2; break;
        case 5: ctx.fillRect(b[i + 1], b[i + 2], b[i + 3], b[i + 4]); i += 5; break;
        case 12: P[b[i + 1]].rect(b[i + 2], b[i + 3], b[i + 4], b[i + 5]); i += 6; break;
        case 2: ctx.fillStyle = rgbaText(b[i + 1], b[i + 2], b[i + 3], b[i + 4]); i += 5; break;
        case 3: ctx.strokeStyle = rgbaText(b[i + 1], b[i + 2], b[i + 3], b[i + 4]); i += 5; break;
        case 4: ctx.lineWidth = b[i + 1]; i += 2; break;
        case 6: ctx.beginPath(); i += 1; break;
        case 7: ctx.moveTo(b[i + 1], b[i + 2]); i += 3; break;
        case 8: ctx.lineTo(b[i + 1], b[i + 2]); i += 3; break;
        case 9: ctx.closePath(); i += 1; break;
        case 10: ctx.fill(); i += 1; break;
        case 11: ctx.stroke(); i += 1; break;
        case 13: ctx.fill(P[b[i + 1]]); i += 2; break;
        case 14: ctx.save(); i += 1; break;   // (0.0.181, the water's wedges on the slopes: 14 save, 15 clip, 16 restore)
        case 15: ctx.clip(); i += 1; break;
        case 16: ctx.restore(); i += 1; break;
        case 17: ctx.drawImage(tex(b[i + 1], b[i + 2]), b[i + 3], b[i + 4]); i += 5; break;
        case 19: ctx.quadraticCurveTo(b[i + 1], b[i + 2], b[i + 3], b[i + 4]); i += 5; break;   // (0.0.184, the surface's: 19 a curve, 20 an opacity,
        case 20: ctx.globalAlpha = b[i + 1]; i += 2; break;                                      // 21 a stone's picture placed, 22 a colour whose opacity
        case 21: ctx.drawImage(stoneTile(b[i + 1]), b[i + 2], b[i + 3]); i += 4; break;        // is written with so many decimals (as the page writes
        case 22: ctx.fillStyle = `rgba(${b[i + 1]},${b[i + 2]},${b[i + 3]},${b[i + 4].toFixed(b[i + 5])})`; i += 6; break;   // it), 23 a gem's colour)
        case 23: ctx.fillStyle = GEMS[b[i + 1]]; i += 2; break;
        case 26: drawLodgeCached(S.lodges[b[i + 1]], LDH.s); i += 2; break;   // (0.0.187: a lodge, the page's kept picture, by its place in S.lodges)
        case 27: ctx.roundRect(b[i + 1], b[i + 2], b[i + 3], b[i + 4], b[i + 5]); i += 6; break;   // (0.0.187: a dam's log)
        case 28: ctx.arc(b[i + 1], b[i + 2], b[i + 3], b[i + 4], b[i + 5]); i += 6; break;   // (0.0.188, the village's works: 28 an arc, 29 an ellipse,
        case 29: ctx.ellipse(b[i + 1], b[i + 2], b[i + 3], b[i + 4], b[i + 5], b[i + 6], b[i + 7]); i += 8; break;   // 30 a fill fading down, its colour's
        case 30: { const gr = ctx.createLinearGradient(0, b[i + 1], 0, b[i + 2]); gr.addColorStop(0, rgbaText(b[i + 3], b[i + 4], b[i + 5], b[i + 6]));   // opacity at
          gr.addColorStop(1, rgbaText(b[i + 3], b[i + 4], b[i + 5], b[i + 7])); ctx.fillStyle = gr; i += 8; break; }   // its top and its foot, in thousandths;
        case 31: ctx.fillStyle = `rgba(200,200,200,${(0.5 * (1 - b[i + 1] / 200)).toFixed(3)})`; i += 2; break;   // 31 the smoke's grey at its age, as the page writes it)
        case 32: ctx.lineCap = b[i + 1] ? "round" : "butt"; i += 2; break;   // (0.0.189, the rivers' plants: 32 a line's cap, 33 a bezier curve,
        case 33: ctx.bezierCurveTo(b[i + 1], b[i + 2], b[i + 3], b[i + 4], b[i + 5], b[i + 6]); i += 7; break;   // 34 translate, 35 rotate; 36 a lily's
        case 34: ctx.translate(b[i + 1], b[i + 2]); i += 3; break;   // lotus is at (fx, fy, lean), 37 it has none: told back into the plant's at,
        case 35: ctx.rotate(b[i + 1]); i += 2; break;               // which drawRiverOver reads)
        case 36: S.rivers[b[i + 1]].plants[b[i + 2]].at = [b[i + 3] + b[i + 4], b[i + 5] + b[i + 6], b[i + 7] + b[i + 8]]; i += 9; break;   // (0.0.192: each as two 32-bit floats)
        case 37: S.rivers[b[i + 1]].plants[b[i + 2]].at = null; i += 3; break;
        case 38: ctx.translate(b[i + 1] + b[i + 2], b[i + 3] + b[i + 4]); i += 5; break;   // (0.0.191, the leaves: 38 translate and 39 rotate, each number
        case 39: ctx.rotate(b[i + 1] + b[i + 2]); i += 3; break;                         // two 32-bit floats, its nearest and what is left over)
        case 40: { const len = b[i + 1] + b[i + 2], n = b[i + 3], gr = ctx.createLinearGradient(0, 0, 0, -len);   // (0.0.192, the lotus: a fill fading from (0, 0)
          for (let k = 0; k < n; k++) gr.addColorStop(b[i + 4 + 2 * k] / 1000, rgbText(b[i + 5 + 2 * k]));     // up to (0, -len), len as two 32-bit floats, its
          ctx.fillStyle = gr; i += 4 + 2 * n; break; }                                                              // stops by thousandths and packed colours)
        case 41: { const x = b[i + 1] + b[i + 2], y = b[i + 3] + b[i + 4], gr = ctx.createRadialGradient(x, y, 0, x, y, b[i + 5] + b[i + 6]), n = b[i + 7];   // (0.0.193, a heart's glow: a fill
          for (let k = 0; k < n; k++) { const j = i + 8 + 5 * k; gr.addColorStop(b[j] / 1000, rgbaText(b[j + 1], b[j + 2], b[j + 3], b[j + 4])); }   // glowing out from a point, its middle and
          ctx.fillStyle = gr; i += 8 + 5 * n; break; }                                                                                          // reach as two 32-bit floats each)
        case 42: { const gr = ctx.createLinearGradient(b[i + 1] + b[i + 2], b[i + 3] + b[i + 4], b[i + 5] + b[i + 6], b[i + 7] + b[i + 8]), den = b[i + 9], n = b[i + 10];   // (0.0.195: a fill fading
          for (let k = 0; k < n; k++) gr.addColorStop(k / den, rgbText(b[i + 11 + k]));   // along a line, its ends as two 32-bit floats each, its stops at k/den)
          ctx.fillStyle = gr; i += 11 + n; break; }
        case 43: ctx.scale(b[i + 1] + b[i + 2], b[i + 3] + b[i + 4]); i += 5; break;   // (0.0.196, the flowers: 43 scale, as two 32-bit floats each; 44 a petal may fly off
        case 44: { const aw = Math.min(1.4, Math.abs(S.windNow || 0));          // from a head here, by the page's own dice, as drawFlowers rolls them)
          if (Math.random() < 0.004 * aw && S.leaves.length < 160) S.leaves.push({ x: b[i + 2] + b[i + 3], y: b[i + 4] + b[i + 5], vy: 0.002, a: Math.random() * 6, life: 0, col: PETAL[b[i + 1]], petal: true });
          i += 6; break; }
        case 25: { const s = RMH.s; drawThing(b[i + 1], (b[i + 2] + b[i + 4] / 10) * s, (b[i + 3] + 4) * s, b[i + 5] / 10 * s); i += 6; break; }   // (0.0.185: a room's thing, the page's drawThing by number; its place in pixels made here from whole numbers, as roomsLayerJS makes it)   // (0.0.185: a room's thing, the page's drawThing by number)
        case 24: ctx.strokeStyle = rgbText(b[i + 1]); i += 2; break;
        case 18: { EG = EG || edges(); const k = b[i + 1]; ctx.drawImage(k === 0 ? EG.top : k === 1 ? EG.left : EG.right, b[i + 2], b[i + 3]); i += 4; break; }   // (0.0.183: a tunnel edge's shading)   // (0.0.182: a kept picture placed, the walls')
        default: i = n;
      } }
  }
