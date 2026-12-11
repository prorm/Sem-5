"""Small geometric emblems for the seven subjects, drawn in the course colour."""

def icon(name):
    return f'<svg class="ico" aria-hidden="true"><use href="#i-{name}"/></svg>'


def emblem(code):
    # Each instance has its own paint server so gradients inherit the course hue.
    fill = f'url(#metal-{code})'
    glass = f'url(#glass-{code})'
    defs = f'''<defs>
    <linearGradient id="metal-{code}" x2="1" y2=".3">
      <stop stop-color="currentColor"/><stop offset=".25" stop-color="white" stop-opacity=".88"/>
      <stop offset=".58" stop-color="currentColor"/><stop offset="1" stop-color="currentColor" stop-opacity=".24"/>
    </linearGradient>
    <linearGradient id="glass-{code}" x2=".7" y2="1">
      <stop stop-color="white"/><stop offset=".33" stop-color="currentColor"/>
      <stop offset="1" stop-color="currentColor" stop-opacity=".25"/>
    </linearGradient></defs>'''
    if code == 'CI51':
        shape = ''.join(f'<g transform="translate(0 {dy})"><path d="M9 15v10a23 9 0 0 0 46 0V15" fill="{fill}"/>'
                        f'<ellipse cx="32" cy="15" rx="23" ry="9" fill="{glass}" stroke="currentColor"/>'
                        '<path d="M13 21q4 3 10 4" stroke="white" fill="none"/></g>' for dy in (24, 12, 0))
    elif code == 'CI52':
        shape = ''.join(f'<ellipse cx="32" cy="32" rx="28" ry="11" transform="rotate({a} 32 32)" stroke="{fill}" fill="none" stroke-width="3"/>' for a in (-30, 30, 90))
        shape += f'<circle cx="32" cy="32" r="7"/><circle cx="16" cy="12" r="4"/><circle cx="55" cy="45" r="4"/>'
    elif code == 'CI53':
        shape = ''.join(f'<path d="M32 5 58 19 32 33 6 19Z" transform="translate(0 {y})" stroke="currentColor" fill="{glass}"/>' for y in (22, 11, 0))
        shape += '<path d="m23 19 9-5 9 5-9 5z" fill="white"/>'
    elif code == 'CI54':
        shape = f'<path d="M32 32C-1-19-5 83 32 32S69 83 32 32Z" fill="none" stroke="{fill}" stroke-width="9"/>'
    elif code == 'AL58':
        shape = f'<path d="M11 6h33v46H11z" opacity=".65"/><path d="M19 13h25l10 11v34H19z" fill="{glass}"/><path d="M44 13v11h10M26 32h21m-21 8h19m-19 8h12" stroke="white" stroke-width="2.5"/>'
    elif code == 'CIE554':
        shape = f'<path d="m19 18-14 14 14 14m26-28 14 14-14 14M38 9 26 55" fill="none" stroke="{fill}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>'
    else:
        shape = f'<path d="M17 12v38m0-8c0-13 30-4 30-26" stroke="{fill}" stroke-width="6" fill="none"/><circle cx="17" cy="12" r="9"/><circle cx="17" cy="50" r="9"/><circle cx="47" cy="13" r="9"/>'
    return f'<svg viewBox="0 0 64 64" class="emblem" fill="{glass}" aria-hidden="true">{defs}{shape}</svg>'
