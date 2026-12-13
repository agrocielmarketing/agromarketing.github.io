/* Ficha de solicitação (financiamentos, refinanciamentos e seguros): etapas, validação e envio direto para a central (CielChat). */
(function () {
  'use strict';
  var card = document.querySelector('[data-ficha]');
  if (!card) return;
  var cfg = JSON.parse(card.getAttribute('data-ficha'));
  var form = card.querySelector('.ficha-form');
  var steps = [].slice.call(form.querySelectorAll('.fx-step'));
  var btnNext = form.querySelector('[data-fx-next]');
  var btnBack = form.querySelector('[data-fx-back]');
  var alertBox = form.querySelector('[data-fx-alert]');
  var cur = 0;
  var q = new URLSearchParams(location.search);
  var opened = Date.now();
  var MARCAS = {
    carro: 'Chevrolet Fiat Volkswagen Ford Toyota Hyundai Renault Honda Jeep Nissan Peugeot Citroën Mitsubishi Kia BYD Caoa Chery RAM'.split(' '),
    moto: 'Honda Yamaha Suzuki Shineray Haojue Dafra Kawasaki BMW Triumph Bajaj'.split(' ')
  };
  MARCAS.utilitario = MARCAS.carro;

  function $(s, c) { return (c || form).querySelector(s); }
  function $$(s, c) { return [].slice.call((c || form).querySelectorAll(s)); }
  function digits(v) { return String(v || '').replace(/\D/g, ''); }
  function val(k) {
    var els = form.elements[k];
    if (!els) return '';
    if (els.length !== undefined && els.tagName !== 'SELECT') { for (var i = 0; i < els.length; i++) if (els[i].checked) return els[i].value; return ''; }
    if (els.type === 'checkbox') return els.checked ? els.value : '';
    return String(els.value || '').trim();
  }
  function fieldOf(k) { return form.querySelector('.fx-field[data-k="' + k + '"]'); }

  /* ---------- máscaras ---------- */
  var masks = {
    cpf: function (v) { v = digits(v).slice(0, 11); return v.replace(/(\d{3})(\d)/, '$1.$2').replace(/(\d{3})\.(\d{3})(\d)/, '$1.$2.$3').replace(/(\d{3})\.(\d{3})\.(\d{3})(\d)/, '$1.$2.$3-$4'); },
    date: function (v) { v = digits(v).slice(0, 8); return v.replace(/(\d{2})(\d)/, '$1/$2').replace(/(\d{2})\/(\d{2})(\d)/, '$1/$2/$3'); },
    cep: function (v) { v = digits(v).slice(0, 8); return v.replace(/(\d{5})(\d)/, '$1-$2'); },
    tel: function (v) { v = digits(v).slice(0, 11); if (v.length > 10) return v.replace(/(\d{2})(\d{5})(\d{0,4})/, '($1) $2-$3'); if (v.length > 6) return v.replace(/(\d{2})(\d{4})(\d{0,4})/, '($1) $2-$3'); if (v.length > 2) return v.replace(/(\d{2})(\d+)/, '($1) $2'); return v; },
    money: function (v) { v = digits(v).replace(/^0+/, '').slice(0, 10); return v ? Number(v).toLocaleString('pt-BR') : ''; },
    int: function (v) { return digits(v).replace(/^0+(\d)/, '$1').slice(0, 5); },
    plate: function (v) { return String(v).toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 7); }
  };
  $$('input[data-t]').forEach(function (inp) {
    var m = masks[inp.getAttribute('data-t')];
    if (m) inp.addEventListener('input', function () { var end = inp.selectionStart === inp.value.length; inp.value = m(inp.value); if (end) inp.setSelectionRange(inp.value.length, inp.value.length); });
  });

  /* ---------- regras ---------- */
  function cpfOk(c) {
    c = digits(c);
    if (c.length !== 11 || /^(\d)\1+$/.test(c)) return false;
    for (var n = 9; n <= 10; n++) { var s = 0; for (var i = 0; i < n; i++) s += Number(c[i]) * (n + 1 - i); if (((s * 10) % 11) % 10 !== Number(c[n])) return false; }
    return true;
  }
  function parseDate(v) {
    var m = /^(\d{2})\/(\d{2})\/(\d{4})$/.exec(v); if (!m) return null;
    var d = new Date(Date.UTC(+m[3], +m[2] - 1, +m[1]));
    return d.getUTCDate() === +m[1] && d.getUTCMonth() === +m[2] - 1 ? d : null;
  }
  function age(d) { var n = new Date(); var a = n.getFullYear() - d.getUTCFullYear(); if (n.getMonth() < d.getUTCMonth() || (n.getMonth() === d.getUTCMonth() && n.getDate() < d.getUTCDate())) a--; return a; }
  function money(k) { return Number(digits(val(k)) || 0); }

  function check(box) {
    var k = box.getAttribute('data-k');
    var v = val(k);
    var req = box.hasAttribute('data-req');
    var inp = box.querySelector('[data-t]');
    var t = inp ? inp.getAttribute('data-t') : '';
    if (!v) return req ? (box.classList.contains('fx-check') ? 'Marque esta opção para continuar.' : (box.tagName === 'FIELDSET' || box.querySelector('select') ? 'Escolha uma opção.' : 'Preencha este campo.')) : '';
    var must = box.getAttribute('data-must');
    if (must && v !== must) return box.getAttribute('data-must-msg');
    if (t === 'cpf' && !cpfOk(v)) return 'CPF inválido. Confira os números.';
    if (t === 'date') { var d = parseDate(v); if (!d) return 'Use o formato dd/mm/aaaa.'; if (k === 'nascimento') { var a = age(d); if (a < 18) return 'É preciso ter 18 anos ou mais.'; if (a > 100) return 'Confira a data.'; } }
    if (t === 'tel') { var p = digits(v); if (p.length < 10 || p.length > 11) return 'Informe DDD + número.'; }
    if (t === 'email' && !/^[^\s@]+@[^\s@]+\.[a-z]{2,}$/i.test(v)) return 'E-mail inválido.';
    if (t === 'cep' && digits(v).length !== 8) return 'CEP precisa ter 8 números.';
    if (t === 'plate' && !/^[A-Z]{3}\d[A-Z0-9]\d{2}$/.test(v)) return 'Placa inválida. Ex.: ABC1D23.';
    if (t === 'money' && !(money(k) > 0)) return 'Informe um valor.';
    if (k === 'entrada') { var total = money('valorVeiculo') || money('valorImovel'); if (total && money('entrada') >= total) return 'A entrada precisa ser menor que o valor do bem.'; }
    if ((k === 'nome' || k === 'mae') && v.split(/\s+/).length < 2) return 'Informe o nome completo.';
    return '';
  }
  function show(box, msg) {
    box.classList.toggle('invalid', !!msg);
    var e = box.querySelector('.fx-err'); if (e) e.textContent = msg || '';
    var i = box.querySelector('input:not([type=radio]):not([type=checkbox]),select'); if (i) i.setAttribute('aria-invalid', msg ? 'true' : 'false');
  }
  function visible(box) { return !box.hidden && !box.closest('[hidden]'); }
  function active(box) { return !box.hidden; } /* campo que vale para esta consulta (não escondido por condição) */
  function validateStep(i) {
    var first = null;
    $$('.fx-field', steps[i]).forEach(function (b) { if (!visible(b)) return; var m = check(b); show(b, m); if (m && !first) first = b; });
    if (first) { var f = first.querySelector('input,select,textarea'); if (f) f.focus({ preventScroll: true }); first.scrollIntoView({ behavior: 'smooth', block: 'center' }); }
    return !first;
  }
  form.addEventListener('change', function (e) { var b = e.target.closest('.fx-field'); if (b && b.classList.contains('invalid')) show(b, check(b)); conditions(); });
  form.addEventListener('input', function (e) { var b = e.target.closest('.fx-field'); if (b && b.classList.contains('invalid') && !check(b)) show(b, ''); }); /* some o erro assim que fica certo, sem pular a tela depois */
  form.addEventListener('focusout', function (e) { var b = e.target.closest('.fx-field'); if (b && b.tagName !== 'FIELDSET' && e.target.value) show(b, check(b)); });

  /* ---------- campos que dependem de outros ---------- */
  function conditions() {
    $$('[data-show]').forEach(function (b) { var p = b.getAttribute('data-show').split('='); var on = p[1].split('|').indexOf(val(p[0])) >= 0; b.hidden = !on; if (!on) show(b, ''); });
    $$('[data-note-when]').forEach(function (n) { n.hidden = val(n.closest('.fx-field').getAttribute('data-k')) !== n.getAttribute('data-note-when'); });
    $$('[data-fx-clear]').forEach(function (btn) { btn.hidden = !btn.closest('fieldset').querySelector('input:checked'); });
    $$('[data-must]').forEach(function (b) { var v = val(b.getAttribute('data-k')); if (v) show(b, check(b)); });
    var tipo = cfg.veiculo || val('tipoVeiculo') || 'carro';
    var dl = document.getElementById('fx-marcas');
    if (dl && dl.getAttribute('data-for') !== tipo) { dl.setAttribute('data-for', tipo); dl.innerHTML = (MARCAS[tipo] || []).map(function (m) { return '<option value="' + m + '">'; }).join(''); }
  }

  /* ---------- CEP ---------- */
  var cep = form.elements.cep;
  if (cep) cep.addEventListener('input', function () {
    var c = digits(cep.value); if (c.length !== 8 || cep.getAttribute('data-ok') === c) return;
    cep.setAttribute('data-ok', c);
    fetch('https://viacep.com.br/ws/' + c + '/json/').then(function (r) { return r.json(); }).then(function (j) {
      if (!j || j.erro) { show(fieldOf('cep'), 'CEP não encontrado. Confira ou preencha o endereço.'); return; }
      show(fieldOf('cep'), '');
      [['endereco', j.logradouro], ['bairro', j.bairro], ['cidade', j.localidade], ['uf', j.uf]].forEach(function (p) {
        var el = form.elements[p[0]]; if (el && p[1] && !el.value) { el.value = p[1]; show(fieldOf(p[0]), ''); }
      });
      var n = form.elements.numero; if (n && !n.value && fieldOf('numero') && visible(fieldOf('numero'))) n.focus();
    }).catch(function () {});
  });

  /* ---------- etapas ---------- */
  var total = steps.length;
  function go(i, focus) {
    steps.forEach(function (s, j) { s.hidden = j !== i; });
    cur = i;
    card.querySelector('[data-fx-n]').textContent = 'Etapa ' + (i + 1) + ' de ' + total;
    card.querySelector('[data-fx-tit]').textContent = steps[i].getAttribute('data-titulo');
    card.querySelector('[data-fx-bar]').style.width = ((i + 1) / total * 100).toFixed(1) + '%';
    btnBack.hidden = i === 0;
    btnNext.innerHTML = i === total - 1 ? 'Enviar solicitação' : 'Continuar <svg class="ic" aria-hidden="true"><use href="#i-arrow"/></svg>';
    btnNext.classList.toggle('btn-yellow', i === total - 1); btnNext.classList.toggle('btn-navy', i !== total - 1);
    alertBox.hidden = true;
    if (i === total - 1) review();
    if (focus !== false) { card.scrollIntoView({ behavior: 'smooth', block: 'start' }); var f = steps[i].querySelector('input:not([type=hidden]),select,textarea'); if (f) setTimeout(function () { f.focus({ preventScroll: true }); }, 350); }
  }
  btnBack.addEventListener('click', function () { if (cur > 0) go(cur - 1); });

  function label(b) { var l = b.querySelector('legend,label'); return l ? l.childNodes[0].textContent.trim() : b.getAttribute('data-k'); }
  function shown(b) {
    var k = b.getAttribute('data-k'); var v = val(k); if (!v) return '';
    if (b.tagName === 'FIELDSET') { var r = b.querySelector('input:checked'); return r ? r.nextElementSibling.textContent : v; }
    var s = b.querySelector('select'); if (s) return s.options[s.selectedIndex].text;
    var inp = b.querySelector('input'); if (inp && inp.getAttribute('data-t') === 'money') return 'R$ ' + v;
    if (b.classList.contains('fx-check')) return 'Sim';
    return v;
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function review() {
    var html = '';
    steps.slice(0, -1).forEach(function (s, i) {
      var rows = $$('.fx-field', s).filter(active).map(function (b) { var v = shown(b); return v && !b.classList.contains('fx-check') ? '<div><dt>' + esc(label(b)) + '</dt><dd>' + esc(v) + '</dd></div>' : ''; }).join('');
      if (rows) html += '<section><header><h4>' + esc(s.getAttribute('data-titulo')) + '</h4><button type="button" data-go="' + i + '">Alterar</button></header><dl>' + rows + '</dl></section>';
    });
    var box = form.querySelector('[data-fx-review]');
    box.innerHTML = '<p class="fx-review-tit">Confira seus dados antes de enviar</p>' + html;
    $$('[data-go]', box).forEach(function (b) { b.addEventListener('click', function () { go(Number(b.getAttribute('data-go'))); }); });
  }

  /* ---------- envio ---------- */
  function kind() { if (cfg.kind) return cfg.kind; var kb = cfg.kind_by; return kb ? kb[val(kb.campo)] : ''; }
  function utm() { try { return JSON.parse(sessionStorage.getItem('agUtm') || '{}'); } catch (_) { return {}; } }
  function payload() {
    var campos = {};
    $$('.fx-field', form).forEach(function (b) {
      var k = b.getAttribute('data-k'); if (k === 'aceite' || k === 'compartilhar' || !active(b)) return;
      var v = val(k); if (!v) return;
      var inp = b.querySelector('[data-t]'); var t = inp && inp.getAttribute('data-t');
      campos[k] = t === 'money' ? digits(v) : v;
    });
    var u = utm();
    var body = { tipo: kind(), campos: campos, aceite: !!val('aceite'), compartilhar: !!val('compartilhar'), pagina: location.href.split('#')[0], site: val('site'), t: String(opened) };
    ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term'].forEach(function (k) { if (u[k]) body[k] = u[k]; });
    return body;
  }
  function fail(msg) { alertBox.innerHTML = msg; alertBox.hidden = false; alertBox.scrollIntoView({ behavior: 'smooth', block: 'center' }); }
  function busy(on, txt) { btnNext.disabled = on; btnBack.disabled = on; btnNext.classList.toggle('is-busy', on); if (txt) btnNext.textContent = txt; }

  function send() {
    busy(true, 'Enviando com segurança…');
    if (!cfg.endpoint) { setTimeout(function () { done('AG-PREVIA'); }, 1200); return; } /* prévia: nada é enviado */
    var slow = setTimeout(function () { btnNext.textContent = 'Registrando na central, só um instante…'; }, 6000);
    var ctrl = window.AbortController ? new AbortController() : null;
    var stop = setTimeout(function () { if (ctrl) ctrl.abort(); }, 75000);
    fetch(cfg.endpoint, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload()), mode: 'cors', credentials: 'omit', signal: ctrl ? ctrl.signal : undefined })
      .then(function (r) { return r.json().catch(function () { return { ok: false }; }).then(function (j) { j.status = r.status; return j; }); })
      .then(function (j) {
        clearTimeout(slow); clearTimeout(stop);
        if (j.ok) return done(j.protocolo);
        busy(false); go(total - 1, false);
        if (j.campos && Object.keys(j.campos).length) {
          var firstStep = null;
          Object.keys(j.campos).forEach(function (k) { var b = fieldOf(k); if (!b) return; show(b, j.campos[k]); var st = steps.indexOf(b.closest('.fx-step')); if (firstStep === null || st < firstStep) firstStep = st; });
          if (firstStep !== null && firstStep !== total - 1) { go(firstStep); return; }
        }
        fail(esc(j.erro || 'Não foi possível enviar agora.') + ' Se precisar, fale com a Agrociel: <a href="tel:+5591993099267">(91) 99309-9267</a>.');
      })
      .catch(function () {
        clearTimeout(slow); clearTimeout(stop); busy(false); go(total - 1, false);
        fail('Não conseguimos enviar agora. Confira sua internet e toque em <b>Enviar solicitação</b> de novo. Seus dados continuam preenchidos.');
      });
  }
  var sent = {};
  function done(prot) {
    form.reset(); form.hidden = true;
    card.querySelector('.ficha-top').hidden = true;
    var ok = card.querySelector('[data-fx-ok]');
    card.querySelector('[data-fx-prot]').textContent = prot || '—';
    ok.hidden = false;
    card.scrollIntoView({ behavior: 'smooth', block: 'start' });
    setTimeout(function () { ok.focus({ preventScroll: true }); }, 400);
    if (window.gtag) window.gtag('event', 'generate_lead', { form: kind() });
    /* Meta: Lead só aqui, depois do protocolo gerado pela central; nunca no clique nem na abertura da página */
    var NOMES = { veiculo_financiamento: 'Financiamento de veiculos de particular', veiculo_refin: 'Refinanciamento de veiculos', veiculo_egv: 'Credito com garantia de veiculo',
      imovel_financiamento: 'Financiamento de imoveis', imovel_refin: 'Refinanciamento de imoveis', seguro_auto: 'Seguro de carro', seguro_moto: 'Seguro de moto' };
    if (window.fbq && prot && /^AG-\d{6}-[A-Z0-9]{4}$/.test(prot) && !sent[prot]) {
      sent[prot] = 1;
      window.fbq('track', 'Lead', { content_name: NOMES[kind()] || kind(), content_category: kind() }, { eventID: prot });
    }
  }

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    if (btnNext.disabled) return;
    if (!validateStep(cur)) return;
    if (cur < total - 1) { go(cur + 1); return; }
    send();
  });

  /* ?tipo=egv abre a consulta com o veículo quitado */
  if (q.get('tipo') === 'egv' && form.elements.quitado) { $$('input[name=quitado]').forEach(function (r) { r.checked = r.value === 'sim'; }); }
  if (q.get('tipo') === 'refin' && form.elements.quitado) { $$('input[name=quitado]').forEach(function (r) { r.checked = r.value === 'nao'; }); }
  /* respostas já marcadas conforme a página (ex.: financiamento já abre em "Comprar um imóvel") */
  Object.keys(cfg.preset || {}).forEach(function (k) { $$('input[name="' + k + '"]').forEach(function (r) { r.checked = r.value === cfg.preset[k]; }); });
  /* "Limpar seleção" nas perguntas opcionais */
  form.addEventListener('click', function (e) {
    var btn = e.target.closest('[data-fx-clear]'); if (!btn) return;
    var fs = btn.closest('fieldset'); $$('input', fs).forEach(function (r) { r.checked = false; });
    show(fs, ''); conditions(); var r = fs.querySelector('input'); if (r) r.focus();
  });
  conditions();

  /* chamada fixa: aparece quando nem o botão do topo nem a ficha estão na tela */
  var sticky = document.querySelector('[data-fx-sticky]');
  var heroBtn = document.querySelector('[data-fx-hero]');
  if (sticky && 'IntersectionObserver' in window) {
    var seen = { hero: true, card: false };
    var upd = function () { var on = !seen.hero && !seen.card && !form.hidden; sticky.classList.toggle('on', on); sticky.setAttribute('aria-hidden', on ? 'false' : 'true'); sticky.tabIndex = on ? 0 : -1; };
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { seen[e.target === card ? 'card' : 'hero'] = e.isIntersecting; }); upd(); }, { threshold: 0.05 });
    io.observe(card); if (heroBtn) io.observe(heroBtn); else seen.hero = false;
  }
  /* link de campanha (…/#consulta): abre direto na ficha */
  if (cfg.abrir || location.hash === '#consulta' || q.has('ficha')) { /* endereços curtos (/simular/…, /cotar/…) abrem direto na ficha */ /* ?ficha=1 funciona mesmo quando a Meta acrescenta parâmetros no fim do link */
    var abre = function () { card.scrollIntoView({ block: 'start' }); };
    if (document.readyState === 'complete') setTimeout(abre, 60); else window.addEventListener('load', function () { setTimeout(abre, 60); });
  }

  /* botões "Faça sua consulta" levam até a ficha */
  [].slice.call(document.querySelectorAll('a[href="#consulta"]')).forEach(function (a) {
    a.addEventListener('click', function (e) { e.preventDefault(); card.scrollIntoView({ behavior: 'smooth', block: 'start' }); var f = steps[cur].querySelector('input,select'); if (f) setTimeout(function () { f.focus({ preventScroll: true }); }, 500); });
  });
})();
