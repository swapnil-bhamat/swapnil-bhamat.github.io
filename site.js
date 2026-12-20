// Fills index.html from content.json. Edit content.json to change the text on the page.
const $ = (id) => document.getElementById(id)

// el('p', { className: 'stack' }, 'text', otherElement): text is always added as text, never as HTML
const el = (tag, props, ...children) => {
  const node = Object.assign(document.createElement(tag), props)
  node.append(...children)
  return node
}

const role = (r) =>
  el('div', { className: 'role' },
    el('h4', {}, r.title),
    el('p', { className: 'period' }, r.period),
    el('ul', {}, ...r.points.map((point) => el('li', {}, point))))

const job = (j) =>
  el('article', { className: 'job' },
    el('div', { className: 'job-head' }, el('h3', {}, j.company), el('p', {}, j.place)),
    el('div', {}, ...j.roles.map(role)))

const project = (p) => {
  const links = el('p', { className: 'actions' }, el('a', { href: p.live, ariaLabel: `Open ${p.name}` }, 'Open the app'))
  if (p.code) links.append(el('a', { href: p.code, ariaLabel: `${p.name} code on GitHub` }, 'View the code'))
  return el('article', {},
    el('img', { loading: 'lazy', width: 960, height: 600, alt: p.alt, src: p.image }),
    el('h3', {}, p.name),
    el('p', {}, p.summary),
    el('p', { className: 'stack' }, p.stack),
    links)
}

const skill = (s) => el('div', {}, el('dt', {}, s.name), el('dd', {}, s.items))

async function start() {
  const res = await fetch('content.json')
  if (!res.ok) throw new Error(`content.json: ${res.status}`)
  const c = await res.json()

  // U+2060 stops a line break after the hyphen in "full-stack"
  $('headline').textContent = c.headline.replaceAll('-', '-\u2060')
  $('intro').replaceChildren(...c.intro.map((text, i) => el('p', { className: i ? '' : 'lead' }, text)))
  for (const a of document.querySelectorAll('[data-link]')) {
    const value = c.links[a.dataset.link]
    a.href = a.dataset.link === 'email' ? `mailto:${value}` : value
    if (a.textContent.includes('@')) a.textContent = value
  }
  $('jobs').replaceChildren(...c.experience.map(job))
  $('projects-intro').textContent = c.projectsIntro
  $('project-list').replaceChildren(...c.projects.map(project))
  $('skill-list').replaceChildren(...c.skills.map(skill))
  // The sections were empty when the browser handled a link such as /#projects
  if (location.hash) document.querySelector(location.hash)?.scrollIntoView()
}

start().catch((error) => {
  console.error(error)
  $('notice').hidden = false
  for (const id of ['experience', 'projects', 'skills']) $(id).hidden = true
})
