# -*- coding: utf-8 -*-
"""Contenido de la web de Grupo Green (textos, servicios, fotos). Todo en español, trato de usted."""

PHONE = '640 29 70 39'
PHONE_TEL = '+34640297039'
EMAIL = 'info@greengroupsl.com'
ADDR = 'Pº del Vint i Dos de Juliol, 618 · 08222 Terrassa (Barcelona)'
INSTAGRAM = 'https://www.instagram.com/greengroupsl/'
FACEBOOK = 'https://www.facebook.com/people/GreenGroup/61574006326306/'

# Fotos: nombre del archivo en assets (sin .webp) y encuadre. None = sin foto por ahora.
SERVICES = [
  dict(id='seguridad', name='Seguridad', title='Servicios de seguridad',
       lede='Vigilantes de seguridad para empresas, establecimientos, comunidades y eventos.',
       photo=('gs-tres', 'center 30%'), side=('gs-dos', 'center 20%'),
       card='Vigilantes de seguridad habilitados, con la autorización de Green Seguridad.',
       h2='Profesionales y experiencia al servicio de su seguridad',
       paras=['La seguridad empieza por estar preparados. Por eso, en <b>Green Seguridad</b> entendemos la seguridad como un compromiso con la protección de las personas, los bienes y las instalaciones.',
              'Nuestros vigilantes están <b>habilitados, formados y preparados para anticiparse</b>, detectar riesgos y actuar cuando hace falta. Adaptamos cada servicio a la forma de trabajar de cada cliente.',
              'Green Seguridad y Vigilancia SL es una empresa de seguridad privada autorizada, con nº de inscripción RSP 2026/003.'],
       subs=[('Vigilancia de instalaciones', ('gs-ig-noche', 'center 40%')),
             ('Hoteles y establecimientos', ('gs-ig-lobby', 'center 30%')),
             ('Empresas y comercios', None),
             ('Comunidades y urbanizaciones', ('gs-ig-casal', 'center 30%')),
             ('Seguridad para eventos', ('gs-ig-festival', 'center 30%')),
             ('Recintos deportivos', ('gs-igualada', 'center 30%'))]),
  dict(id='auxiliares', name='Servicios auxiliares', title='Servicios auxiliares',
       lede='Controladores de acceso, auxiliares de servicio, portería, conserjería y parking.',
       photo=('gg-igualada', 'center 45%'), side=('hero-poster', 'center 40%'),
       card='Controladores de acceso, auxiliares, portería, conserjería y parking.',
       h2='Personas que cuidan cada detalle de su día a día',
       paras=['Los servicios auxiliares son el primer contacto de sus clientes, vecinos o visitantes. Por eso trabajamos con <b>personal cercano, discreto y bien formado</b>.',
              'Controlamos accesos, atendemos al público, damos apoyo operativo y gestionamos aparcamientos, <b>con un responsable que coordina el servicio</b> en todo momento.'],
       subs=[('Controladores de acceso', ('gg-malalts', 'center 60%')),
             ('Auxiliares de servicio', ('hero-poster', 'center 40%')),
             ('Portería y conserjería', ('gg-conserje-1', 'center 35%')),
             ('Gestión de parking', ('gg-parking2', 'center 60%')),
             ('Recepción y atención al público', ('gg-azul', 'center 70%')),
             ('Control de accesos en hoteles', ('gg-hotelarts', 'center 80%'))]),
  dict(id='eventos', name='Eventos', title='Servicios para eventos',
       lede='Personal para conciertos, festivales, fiestas, ferias y eventos deportivos.',
       photo=('gs-confeti', 'center 35%'), side=('gg-clotilde', 'center 40%'),
       card='Control de accesos, seguridad, montaje y parking para todo tipo de eventos.',
       h2='Su evento, de principio a fin',
       paras=['Organizamos el personal de su evento <b>desde el montaje hasta el cierre</b>: control de accesos, seguridad, atención al público y gestión de aparcamientos.',
              'Tenemos experiencia en <b>conciertos, festivales, fiestas populares, salas y eventos deportivos</b> de todo tamaño, en Cataluña y en el resto de España.'],
       subs=[('Conciertos y festivales', ('gg-clotilde', 'center 40%')),
             ('Salas y discotecas', ('gg-costabreve', 'center 40%')),
             ('Eventos deportivos', ('gg-cycling', 'center 60%')),
             ('Fiestas populares', ('gs-pirotecnia', 'center 30%')),
             ('Personal de montaje', None),
             ('Parking de eventos', ('gg-portada', 'center 20%'))]),
  dict(id='limpieza', name='Limpieza', title='Servicios de limpieza',
       lede='Limpieza diaria, por horas o puntual para empresas, comunidades y eventos.',
       photo=('gg-limpieza', 'center 40%'), side=('gg-limpieza', 'center 30%'),
       card='Limpieza de oficinas, comunidades, cristales y fin de obra.',
       h2='Espacios limpios, cuidados y a punto',
       paras=['Con <b>City Serveis</b>, la empresa de limpieza del grupo, mantenemos sus instalaciones limpias con <b>personal cualificado, productos específicos y maquinaria adaptada</b>.',
              'Trabajamos con limpieza diaria, por horas o servicios puntuales, siempre con un responsable que supervisa la calidad.'],
       subs=[('Limpieza y desinfección', None), ('Housekeeping', None),
             ('Limpieza industrial', None), ('Limpieza de fin de obra', None),
             ('Limpieza convencional', ('gg-limpieza', 'center 30%')), ('Limpiezas puntuales', None)]),
  dict(id='jardineria', name='Jardinería', title='Servicios de jardinería',
       lede='Mantenimiento de jardines y zonas verdes para comunidades, empresas y espacios públicos.',
       photo=None, side=None,
       card='Mantenimiento de jardines, poda, desbroce y riego.',
       h2='Zonas verdes cuidadas todo el año',
       paras=['Cuidamos sus jardines y zonas verdes con <b>visitas periódicas o trabajos puntuales</b>, adaptados a cada temporada.',
              'Nos ocupamos del corte de césped, la poda, el desbroce y el mantenimiento del riego, para que sus espacios estén siempre a punto.'],
       subs=[('Mantenimiento de jardines', None), ('Poda y desbroce', None), ('Sistemas de riego', None),
             ('Zonas verdes de comunidades', None), ('Plantación y reposición', None), ('Limpieza de zonas exteriores', None)]),
  dict(id='mantenimiento', name='Mantenimiento', title='Servicios de mantenimiento',
       lede='Mantenimiento de edificios e instalaciones: reparaciones, electricidad, fontanería y pintura.',
       photo=None, side=None,
       card='Mantenimiento de edificios, reparaciones, electricidad y fontanería.',
       h2='Sus instalaciones, siempre en buen estado',
       paras=['Nos encargamos del <b>mantenimiento preventivo y correctivo</b> de edificios, comunidades e instalaciones.',
              'Resolvemos pequeñas reparaciones, trabajos de electricidad, fontanería y pintura, con <b>respuesta rápida</b> y un único interlocutor.'],
       subs=[('Mantenimiento de edificios', None), ('Pequeñas reparaciones', None), ('Electricidad', None),
             ('Fontanería', None), ('Pintura', None), ('Mantenimiento preventivo', None)]),
]

COMPANIES = [
  dict(name='Green Group', short='Servicios auxiliares', logo='logo-gg', circ='circ-gg', offer=['Controladores de acceso','Auxiliares de servicio','Portería y conserjería','Parking'], photo=('gg-malalts', 'center 60%'),
       text='Controladores de acceso, auxiliares de servicio, portería, conserjería y parking.', link='auxiliares'),
  dict(name='Green Seguridad', short='Seguridad privada', logo='logo-gs', circ='circ-gs', offer=['Vigilantes de seguridad','Seguridad para empresas','Seguridad en eventos'], photo=('gs-dos', 'center 25%'),
       text='Empresa de seguridad privada autorizada, con nº de inscripción RSP 2026/003.', link='seguridad'),
  dict(name='City Serveis', short='Servicios de limpieza', logo='logo-city', circ='circ-city', offer=['Limpieza de oficinas','Limpieza de comunidades','Limpieza de cristales','Limpieza de eventos'], photo=('gg-limpieza', 'center 35%'),
       text='Limpieza industrial, oficinas, hospitales, comunidades y cristales.', link='limpieza'),
  dict(name='Trego Group', short='Servicios integrales', logo='logo-trego', circ='circ-trego', offer=['Personal de montaje','Jardinería','Mantenimiento de instalaciones'], photo=None,
       text='Personal de montaje, jardinería y mantenimiento de instalaciones.', link='mantenimiento'),
]

SECTORS = [
  ('Comunidades y urbanizaciones', ('gs-ig-casal', 'center 30%'), 'seguridad'),
  ('Eventos y espectáculos', ('gg-clotilde', 'center 40%'), 'eventos'),
  ('Hoteles y establecimientos', ('gs-ig-lobby', 'center 30%'), 'seguridad'),
  ('Instalaciones deportivas', ('gs-igualada', 'center 30%'), 'eventos'),
  ('Ocio nocturno', ('gg-costabreve', 'center 40%'), 'eventos'),
  ('Empresas y oficinas', None, 'auxiliares'),
  ('Industria y logística', None, 'mantenimiento'),
]

WHY = [
  ('Cercanía y trato personal', 'Un responsable que conoce su servicio y responde cuando lo necesita.'),
  ('Personal formado', 'Equipos seleccionados y en formación continua.'),
  ('Disponibilidad 24/7', 'También noches, fines de semana y festivos.'),
  ('Todo en un mismo grupo', 'Seguridad, auxiliares, limpieza, jardinería y mantenimiento con un único interlocutor.'),
]

# Fotos de la portada, en el orden en que salen (número K = archivo hero-K; no cambia nunca)
HERO_ORDER = [9, 18, 20, 16, 6, 8, 12, 10, 5, 17, 2, 11, 13, 14, 15, 19, 7, 4]
