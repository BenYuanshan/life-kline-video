"""V3.4: four reusable visual systems; red up, green down in every theme."""
THEMES={
 'paper':((47,42,34),(153,112,52),(177,61,45),(50,119,91),(124,113,97),(221,211,193),(246,240,227),'LIFE / CHRONICLE'),
 'ink':((29,39,39),(133,105,65),(174,52,47),(40,107,93),(99,111,106),(213,219,210),(239,242,231),'水墨 · 纪年'),
 'blackgold':((243,231,205),(225,180,88),(241,100,82),(85,192,150),(175,166,145),(67,65,58),(25,28,30),'史诗 · 黑金'),
 'terminal':((217,231,238),(105,176,226),(249,91,100),(75,205,154),(142,170,186),(40,59,76),(14,26,37),'LIFE / MARKET'),
}

def palette(name):
    if name not in THEMES:raise ValueError('Choose one of: '+', '.join(THEMES))
    return ';'.join(f'{key}={value!r}' for key,value in zip('IGRVMLP',THEMES[name][:7]))

def style_source(source,name):
    label=THEMES[name][-1]
    source=source.replace('LIFE / CHRONICLE',label)
    if name=='terminal':
        source=source.replace('叙事指数 / 100','LIFE INDEX / 100').replace('终 章 / 一生回望','LIFE / SUMMARY')
    if name=='ink':source=source.replace('人 生 K 线','人 生 纪 年')
    return source
