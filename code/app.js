const slides = document.querySelectorAll('.slide');
let cur = 0;

function show(n) {
  slides[cur].classList.remove('active');
  cur = Math.max(0, Math.min(n, slides.length - 1));
  slides[cur].classList.add('active');
  document.getElementById('page-info').textContent = (cur + 1) + ' / ' + slides.length;
  document.getElementById('btn-prev').disabled = cur === 0;
  document.getElementById('btn-next').disabled = cur === slides.length - 1;
}

document.getElementById('btn-prev').addEventListener('click', () => show(cur - 1));
document.getElementById('btn-next').addEventListener('click', () => show(cur + 1));

document.addEventListener('keydown', e => {
  if (e.key === 'ArrowRight' || e.key === 'ArrowDown') show(cur + 1);
  if (e.key === 'ArrowLeft'  || e.key === 'ArrowUp')   show(cur - 1);
});

show(0);

document.getElementById('btn-pdf').addEventListener('click', async () => {
  const btn = document.getElementById('btn-pdf');
  btn.disabled = true;
  btn.textContent = '생성 중...';

  const W = 1280, H = 720;
  const { jsPDF } = window.jspdf;
  const pdf = new jsPDF({ orientation: 'landscape', unit: 'px', format: [W, H], hotfixes: ['px_scaling'] });

  const nav = document.getElementById('nav');
  nav.style.display = 'none';

  for (let i = 0; i < slides.length; i++) {
    btn.textContent = `생성 중... (${i + 1}/${slides.length})`;

    slides.forEach((s, j) => {
      s.style.display = j === i ? 'flex' : 'none';
      s.style.opacity = '1';
      s.style.width = W + 'px';
      s.style.height = H + 'px';
    });

    await new Promise(r => setTimeout(r, 80));

    const canvas = await html2canvas(slides[i], {
      scale: 2,
      useCORS: true,
      backgroundColor: '#1a1a2e',
      width: W,
      height: H,
      windowWidth: W,
      windowHeight: H,
      scrollX: 0,
      scrollY: 0,
    });

    const imgData = canvas.toDataURL('image/jpeg', 0.95);
    if (i > 0) pdf.addPage([W, H], 'landscape');
    pdf.addImage(imgData, 'JPEG', 0, 0, W, H);
  }

  // 복원
  slides.forEach(s => {
    s.style.display = '';
    s.style.opacity = '';
    s.style.width = '';
    s.style.height = '';
  });
  nav.style.display = '';
  show(cur);

  pdf.save('고로_용선품질_예측_발표.pdf');
  btn.disabled = false;
  btn.textContent = 'PDF 저장';
});
