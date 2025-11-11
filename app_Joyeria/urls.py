from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('categoria/<int:categoria_id>/', views.categoria, name='categoria'),
    path('producto/<int:producto_id>/', views.producto, name='producto'),
    path('cuenta/', views.iniciar_sesion, name='iniciar_sesion'),
    path('cerrar-sesion/', views.cerrar_sesion, name='cerrar_sesion'),
    path('crear-cuenta/', views.crear_cuenta, name='crear_cuenta'),
    path('crear-cuenta2/', views.crear_cuenta2, name='crear_cuenta2'),
    path('carrito/', views.carrito, name='carrito'),
    path('agregar-carrito/<int:producto_id>/', views.agregar_al_carrito, name='agregar_al_carrito'),
    path('eliminar-carrito/<int:item_id>/', views.eliminar_del_carrito, name='eliminar_del_carrito'),
    path('procesar-pago/', views.procesar_pago, name='procesar_pago'),
]