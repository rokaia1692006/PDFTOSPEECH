const form = document.getElementById('uploadForm');
const button = form.querySelector('button');
const progressBar = document.createElement('div');
progressBar.className = 'progress';
document.body.appendChild(progressBar);

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  const formData = new FormData(form);
  button.disabled = true;
  button.textContent = 'Processing...';
  progressBar.textContent = 'Starting...';

  const checkStatus = async () => {
    const res = await fetch('http://127.0.0.1:8000/status');
    const data = await res.json();
    if (data.status === 'in_progress') {
      progressBar.textContent = `Converting ${data.current}/${data.total}`;
      setTimeout(checkStatus, 1500);
    } else if (data.status === 'done') {
      progressBar.textContent = 'Merging complete.';
      button.textContent = 'Download Ready';
      button.disabled = false;
    } else setTimeout(checkStatus, 1000);
  };
  checkStatus();

  const response = await fetch('http://127.0.0.1:8000/convert', { method: 'POST', body: formData });
  if (!response.ok) {
    alert('Conversion failed');
    button.disabled = false;
    button.textContent = 'Convert';
    return;
  }
  const blob = await response.blob();
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = 'audiobook.wav';
  a.click();
  progressBar.textContent = 'Done.';
});
