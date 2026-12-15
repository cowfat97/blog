/* Client-side archive. Design: ../.mkdocs/REFACTOR.md */
(() => {
  const script = document.currentScript;
  const siteRoot = new URL('../', script.src);
  let indexPromise;
  let dispose = () => {};
  const loadIndex = () => indexPromise ||= fetch(new URL('assets/notes-index.json', siteRoot))
    .then(response => { if (!response.ok) throw new Error('index unavailable'); return response.json(); })
    .catch(error => { indexPromise = null; throw error; });

  function init() {
    dispose();
    const container = document.getElementById('notes-catalog');
    if (!container) return;
    const controller = new AbortController();
    let active = true;
    dispose = () => { active = false; controller.abort(); };
    const options = { signal: controller.signal };
    const query = container.querySelector('#notes-query');
    const filters = container.querySelector('#notes-filters');
    const sort = container.querySelector('#notes-sort');
    const status = container.querySelector('#notes-status');
    const results = container.querySelector('#notes-results');
    const pagination = container.querySelector('#notes-pagination');
    const reset = container.querySelector('#notes-reset');
    const labels = {
      project: { Model: 'Model', Agent: 'Agent', Embodied: 'Embodied', Archive: 'Archive' },
      category: { Inference: '推理', Training: '训练', Architecture: '架构', Memory: '记忆', Tool: '工具',
        Planning: '规划', Evaluation: '评估', Perception: '感知', Control: '控制', Simulation: '仿真' },
      type: { Theory: '原理', Tutorial: '教程', Experiment: '实验', Practice: '实践', Reading: '阅读', Insight: '思考' }
    };
    const fields = { project: '项目', category: '分类', type: '类型', tag: '标签' };
    const selected = { project: '', category: '', type: '', tag: '' };
    const describe = (field, value) => Object.hasOwn(labels[field] || {}, value) ? labels[field][value] : value;
    const caption = row => [row.project, describe('category', row.category), describe('type', row.type)].filter(Boolean).join(' / ');
    let rows = [], page = 1, legacy = false;
    const pageSize = 10;

    function readLocation() {
      const params = new URL(location.href).searchParams;
      query.value = params.get('query') || '';
      for (const field of Object.keys(fields)) selected[field] = params.get(field) || '';
      legacy = !!selected.category && !selected.project
        && rows.some(r => r.legacy_category === selected.category);
      const requestedSort = params.get('sort');
      sort.value = requestedSort === 'relevance' ? 'relevance' : 'title';
      page = Math.max(1, Number.parseInt(params.get('page'), 10) || 1);
    }
    function writeLocation() {
      const url = new URL(location.href);
      for (const key of ['query', ...Object.keys(fields), 'sort', 'page']) url.searchParams.delete(key);
      if (query.value.trim()) url.searchParams.set('query', query.value.trim());
      for (const [key, value] of Object.entries(selected)) if (value) url.searchParams.set(key, value);
      if (sort.value !== 'title') url.searchParams.set('sort', sort.value);
      if (page > 1) url.searchParams.set('page', page);
      if (url.href !== location.href) history.pushState({}, '', url);
    }
    function highlight(element, text, tokens) {
      if (!tokens.length) { element.textContent = text; return; }
      const pattern = tokens.map(token => token.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|');
      const expression = new RegExp(pattern, 'giu');
      let cursor = 0;
      for (const match of text.matchAll(expression)) {
        element.append(document.createTextNode(text.slice(cursor, match.index)));
        const mark = document.createElement('mark');
        mark.textContent = match[0];
        element.append(mark);
        cursor = match.index + match[0].length;
      }
      element.append(document.createTextNode(text.slice(cursor)));
    }
    function accepts(row, field) {
      const value = selected[field];
      if (!value) return true;
      if (field === 'tag') return row.tags.includes(value);
      return row[field === 'category' && legacy ? 'legacy_category' : field] === value;
    }
    function facetButton(field, value) {
      const button = document.createElement('button');
      button.type = 'button';
      button.dataset[field] = value;
      button.setAttribute('aria-pressed', String(selected[field] === value));
      button.textContent = value ? describe(field, value) : '全部';
      return button;
    }
    function renderFilters() {
      filters.replaceChildren();
      for (const [field, title] of Object.entries(fields)) {
        const group = document.createElement('div');
        group.className = 'catalog-facet';
        group.setAttribute('role', 'group');
        group.setAttribute('aria-label', title);
        const label = document.createElement('span');
        label.textContent = title;
        const choices = document.createElement('div');
        choices.append(facetButton(field, ''));
        let values;
        if (field === 'tag') {
          const counts = new Map();
          for (const row of rows) {
            if (!['project', 'category', 'type'].every(key => accepts(row, key))) continue;
            for (const tag of row.tags) counts.set(tag, (counts.get(tag) || 0) + 1);
          }
          const tags = [...counts.keys()].sort((a, b) => counts.get(b) - counts.get(a) || a.localeCompare(b, 'zh-CN'));
          values = tags.slice(0, 7);
          if (tags.length > values.length) {
            const more = document.createElement('select');
            more.id = 'notes-all-tags';
            more.setAttribute('aria-label', '更多标签');
            more.add(new Option('更多标签 (' + tags.length + ')', ''));
            for (const tag of tags.sort((a, b) => a.localeCompare(b, 'zh-CN'))) {
              more.add(new Option(tag + ' (' + counts.get(tag) + ')', tag));
            }
            choices.append(more);
          }
        } else {
          const names = new Set(rows.filter(row => field !== 'category' || accepts(row, 'project')).map(row => row[field]).filter(Boolean));
          values = [...new Set([...Object.keys(labels[field]).filter(value => names.has(value)), ...names])];
        }
        if (selected[field] && !values.includes(selected[field])) values.push(selected[field]);
        for (const value of values) choices.insertBefore(facetButton(field, value), choices.querySelector('select'));
        group.append(label, choices);
        filters.append(group);
      }
    }
    function render(updateUrl = false) {
      const tokens = [...new Set(query.value.trim().toLowerCase().split(/\s+/u).filter(Boolean))];
      const matches = rows.filter(row => Object.keys(fields).every(field => accepts(row, field)) &&
        tokens.every(token => row.searchText.includes(token)));
      const score = row => tokens.reduce((total, token) => total + (row.title.toLowerCase().includes(token) ? 10 : 1), 0);
      matches.sort((a, b) => (sort.value === 'relevance' ? score(b) - score(a) : 0) || a.title.localeCompare(b.title, 'zh-CN'));
      const totalPages = Math.max(1, Math.ceil(matches.length / pageSize));
      page = Math.min(page, totalPages);
      if (updateUrl) writeLocation();
      renderFilters();
      reset.hidden = !(tokens.length || Object.values(selected).some(Boolean));
      status.textContent = `找到 ${matches.length} 篇笔记`;
      results.replaceChildren();
      for (const row of matches.slice((page - 1) * pageSize, page * pageSize)) {
        const card = document.createElement('article'); card.className = 'note-card';
        const label = document.createElement('span'); label.className = 'catalog-caption'; label.textContent = caption(row);
        const heading = document.createElement('h2');
        const link = document.createElement('a'); link.href = new URL(row.url, siteRoot).href;
        highlight(link, row.title, tokens); heading.append(link);
        const summary = document.createElement('p');
        let excerpt = row.summary;
        const firstMatch = tokens.length ? row.text.toLowerCase().indexOf(tokens[0]) : -1;
        if (firstMatch >= 0) {
          const start = Math.max(0, firstMatch - 45);
          excerpt = (start ? '…' : '') + row.text.slice(start, start + 200) + (start + 200 < row.text.length ? '…' : '');
        }
        if (row.has_content === false) summary.textContent = '正文待补';
        else highlight(summary, excerpt, tokens);
        const tags = document.createElement('div');
        tags.className = 'catalog-tags';
        for (const tag of row.tags) tags.append(facetButton('tag', tag));
        card.append(label, heading, summary, tags);
        results.append(card);
      }
      if (!matches.length) {
        const empty = document.createElement('p'); empty.textContent = '没有找到匹配的笔记。试试更短的关键词，或清除筛选。';
        results.append(empty);
      }
      pagination.replaceChildren();
      if (matches.length > pageSize) {
        const previous = document.createElement('button'); previous.type = 'button'; previous.textContent = '上一页'; previous.disabled = page === 1;
        const next = document.createElement('button'); next.type = 'button'; next.textContent = '下一页'; next.disabled = page === totalPages;
        const counter = document.createElement('span'); counter.textContent = `${page} / ${totalPages}`;
        for (const [button, delta] of [[previous, -1], [next, 1]]) button.addEventListener('click', () => {
          page += delta; render(true); container.scrollIntoView({ block: 'start' });
          container.querySelector('#notes-status').focus({ preventScroll: true });
        }, options);
        pagination.append(previous, counter, next);
      }
    }
    function choose(field, value) {
      if (field === 'project') selected.category = '';
      if (field === 'project' || field === 'category') legacy = false;
      // Old category-only links identify folders. Qualify colliding taxonomy names.
      if (field === 'category' && value && !selected.project && rows.some(r => r.legacy_category === value)) {
        const projects = new Set(rows.filter(r => r.category === value).map(r => r.project));
        if (projects.size === 1) selected.project = [...projects][0];
      }
      selected[field] = value;
      page = 1;
      render(true);
      const button = [...filters.querySelectorAll('button')].find(b => b.dataset[field] === value);
      button?.focus({ preventScroll: true });
    }
    container.addEventListener('click', event => {
      const button = event.target.closest('button');
      if (!button) return;
      const field = Object.keys(fields).find(key => Object.hasOwn(button.dataset, key));
      if (!field) return;
      const fromResult = results.contains(button);
      choose(field, button.dataset[field]);
      if (fromResult) filters.scrollIntoView({ block: 'start' });
    }, options);
    filters.addEventListener('change', event => {
      if (event.target.id === 'notes-all-tags') choose('tag', event.target.value);
    }, options);
    reset.addEventListener('click', () => {
      query.value = '';
      for (const field of Object.keys(fields)) selected[field] = '';
      legacy = false;
      sort.value = 'title';
      page = 1;
      render(true);
      query.focus();
    }, options);
    loadIndex().then(data => {
      if (!active) return;
      rows = data.map(row => ({ ...row, tags: row.tags || [],
        searchText: [row.title, row.text, caption(row), row.category, row.type, ...(row.tags || [])].join(' ').toLowerCase() }));
      readLocation();
      render();
    }).catch(() => { if (active) status.textContent = '索引暂时无法加载，请刷新页面重试，或使用下方目录阅读。'; });
    container.querySelector('form').addEventListener('submit', event => {
      event.preventDefault(); page = 1; sort.value = query.value.trim() ? 'relevance' : 'title'; render(true);
    }, options);
    sort.addEventListener('change', () => { page = 1; render(true); }, options);
    window.addEventListener('popstate', () => { readLocation(); render(); }, options);
  }
  if (typeof document$ !== 'undefined') document$.subscribe(init);
  else if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
