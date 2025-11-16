(function(){
  const body  = document.body;
  const modal = document.getElementById('sale-item-modal');
  if(!modal) return;
  const form  = document.getElementById('sale-item-form');

  function openModal(){
    modal.classList.remove('hidden');
    body.classList.add('modal-open'); // если блокируешь фон в CSS
  }
  function closeModal(){
    modal.classList.add('hidden');
    body.classList.remove('modal-open');
    if (form) form.reset();
  }

  document.querySelectorAll('[data-open-sale-item]').forEach(btn=>{
    btn.addEventListener('click', openModal, {passive:true});
  });

  modal.addEventListener('click', (e)=>{
    if(e.target.dataset.close !== undefined) closeModal();
  });

  document.addEventListener('keydown', (e)=>{
    if(!modal.classList.contains('hidden') && e.key === 'Escape') closeModal();
  });

  modal.querySelectorAll('[data-close]').forEach(b=>{
    b.addEventListener('click', closeModal);
  });

  // По умолчанию — нативная отправка формы (надежно, без JS).
  // Если хочешь AJAX, раскомментируй ниже и убедись, что сервер отдаёт JSON {ok:true}.
  /*
  function getCookie(name){
    const m = document.cookie.match('(^|;)\\s*'+name+'\\s*=\\s*([^;]+)');
    return m ? m.pop() : '';
  }
  const csrftoken = getCookie('csrftoken');

  form.addEventListener('submit', async (e)=>{
    e.preventDefault();
    const fd = new FormData(form);
    const res = await fetch(form.action, {
      method: 'POST',
      headers: { 'X-CSRFToken': csrftoken },
      body: fd
    });
    let data = {};
    try{ data = await res.json(); }catch(_){}
    if(res.ok && data.ok){
      closeModal();
      location.reload();
    }else{
      alert('Не удалось сохранить позицию.');
    }
  });
  */
})();