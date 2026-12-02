/* ===== MODAL DE PERFIL DA EQUIPE / COLABORADORES ===== */
(function () {
  const dataEl = document.getElementById('team-members-data');
  const modal = document.getElementById('team-modal');
  if (!dataEl || !modal) return;

  let membersList = [];
  try {
    membersList = JSON.parse(dataEl.textContent || '[]');
  } catch (err) {
    return;
  }

  const membersById = new Map(membersList.map(m => [String(m.id), m]));

  let i18n = {};
  const i18nEl = document.getElementById('portfolio-i18n');
  if (i18nEl) {
    try { i18n = JSON.parse(i18nEl.textContent || '{}'); } catch (e) {}
  }
  const T = {
    about: i18n.teamAbout || 'Sobre',
    skills: i18n.teamSkills || 'Competências',
    exp: i18n.teamExp || 'Experiência',
  };

  const btnClose = document.getElementById('team-modal-close');
  const tmPhotoImg = document.getElementById('tm-photo-img');
  const tmPhotoIcon = document.getElementById('tm-photo-icon');
  const tmPhotoHint = document.getElementById('tm-photo-hint');
  const tmName = document.getElementById('tm-name');
  const tmRole = document.getElementById('tm-role');
  const tmLocText = document.getElementById('tm-location-text');
  const tmLocWrap = document.getElementById('tm-location');
  const tmSocials = document.getElementById('tm-socials');
  const tmBody = document.getElementById('tm-body');

  function esc(value) {
    return String(value || '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function buildBody(m) {
    let html = '';

    if (m.bio) {
      html += `
        <div class="team-modal-sub"><i class="fas fa-user-circle"></i> ${esc(T.about)}</div>
        <div class="team-modal-bio">${esc(m.bio)}</div>
      `;
    }

    if (Array.isArray(m.skills) && m.skills.length) {
      const skillsHTML = m.skills.map(s => `<span class="team-modal-skill">${esc(s)}</span>`).join('');
      html += `
        <div class="team-modal-sub"><i class="fas fa-code"></i> ${esc(T.skills)}</div>
        <div class="team-modal-skills">${skillsHTML}</div>
      `;
    }

    if (Array.isArray(m.exp) && m.exp.length) {
      const expHTML = m.exp.map(e => `
        <div class="team-modal-titem">
          <div class="team-modal-tcargo">${esc(e.cargo)}</div>
          <div class="team-modal-tempresa"><i class="fas fa-building"></i>${esc(e.empresa)}</div>
          <span class="team-modal-tperiodo">${esc(e.periodo)}</span>
          <div class="team-modal-tdesc">${esc(e.desc)}</div>
        </div>
      `).join('');
      html += `
        <div class="team-modal-sub"><i class="fas fa-briefcase"></i> ${esc(T.exp)}</div>
        <div class="team-modal-timeline">${expHTML}</div>
      `;
    }

    return html;
  }

  let _scrollY = 0;

  function openModal(memberId) {
    const m = membersById.get(String(memberId));
    if (!m) return;

    tmName.textContent = m.name || '';
    tmRole.textContent = m.role || '';
    if (tmLocWrap && tmLocText) {
      tmLocText.textContent = m.location || '';
      tmLocWrap.style.display = m.location ? 'flex' : 'none';
    }
    tmBody.innerHTML = buildBody(m);

    let socialsHTML = '';
    if (m.github) socialsHTML += `<a href="${esc(m.github)}" target="_blank" rel="noopener noreferrer" title="GitHub"><i class="fab fa-github"></i></a>`;
    if (m.linkedin) socialsHTML += `<a href="${esc(m.linkedin)}" target="_blank" rel="noopener noreferrer" title="LinkedIn"><i class="fab fa-linkedin"></i></a>`;
    if (m.portfolio) socialsHTML += `<a href="${esc(m.portfolio)}" target="_blank" rel="noopener noreferrer" title="Portfólio"><i class="fas fa-globe"></i></a>`;
    tmSocials.innerHTML = socialsHTML;

    if (m.photo) {
      tmPhotoImg.src = m.photo;
      tmPhotoImg.alt = m.name || '';
      tmPhotoImg.style.display = 'block';
      if (tmPhotoIcon) tmPhotoIcon.style.display = 'none';
      if (tmPhotoHint) tmPhotoHint.style.display = 'none';
    } else {
      tmPhotoImg.style.display = 'none';
      if (tmPhotoIcon) tmPhotoIcon.style.display = '';
      if (tmPhotoHint) tmPhotoHint.style.display = '';
    }

    _scrollY = window.scrollY;
    document.body.style.position = 'fixed';
    document.body.style.top = `-${_scrollY}px`;
    document.body.style.width = '100%';

    modal.classList.add('open');
  }

  function closeModal() {
    modal.classList.remove('open');
    document.body.style.position = '';
    document.body.style.top = '';
    document.body.style.width = '';
    window.scrollTo(0, _scrollY);
  }

  document.addEventListener('click', e => {
    const card = e.target.closest('.team-card[data-member-id]');
    if (card) {
      openModal(card.dataset.memberId);
    }
  });

  if (btnClose) btnClose.addEventListener('click', closeModal);
  modal.addEventListener('click', e => {
    if (e.target === modal) closeModal();
  });
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && modal.classList.contains('open')) closeModal();
  });
})();

