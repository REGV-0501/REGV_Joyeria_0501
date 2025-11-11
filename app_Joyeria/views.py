from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from decimal import Decimal
from .models import Producto, Categoria, Carrito, Pedido, DetallePedido, InformacionPedido
from .forms import RegistroForm, InformacionEnvioForm

def index(request):
    categorias = Categoria.objects.all()
    productos_destacados = Producto.objects.all()[:6]
    return render(request, 'index.html', {
        'categorias': categorias,
        'productos_destacados': productos_destacados
    })

def categoria(request, categoria_id):
    categoria_obj = get_object_or_404(Categoria, id=categoria_id)
    productos = Producto.objects.filter(categoria=categoria_obj)
    return render(request, 'categoria.html', {
        'categoria': categoria_obj,
        'productos': productos
    })

def producto(request, producto_id):
    producto_obj = get_object_or_404(Producto, id=producto_id)
    productos_relacionados = Producto.objects.filter(
        categoria=producto_obj.categoria
    ).exclude(id=producto_id)[:2]
    return render(request, 'producto.html', {
        'producto': producto_obj,
        'productos_relacionados': productos_relacionados
    })

def iniciar_sesion(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f'Bienvenido {user.username}!')
            return redirect('index')
        else:
            messages.error(request, 'Usuario o contraseña incorrectos')
    return render(request, 'cuenta.html')

def cerrar_sesion(request):
    logout(request)
    messages.success(request, 'Has cerrado sesión correctamente')
    return redirect('index')

def crear_cuenta(request):
    if request.method == 'POST':
        form = RegistroForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Cuenta creada exitosamente!')
            return redirect('crear_cuenta2')
    else:
        form = RegistroForm()
    return render(request, 'crear_cuenta.html', {'form': form})

@login_required
def crear_cuenta2(request):
    if request.method == 'POST':
        form = InformacionEnvioForm(request.POST)
        if form.is_valid():
            info_envio = form.save(commit=False)
            info_envio.usuario = request.user
            info_envio.save()
            messages.success(request, 'Información de envío guardada correctamente!')
            return redirect('index')
    else:
        form = InformacionEnvioForm()
    return render(request, 'crear_cuenta2.html', {'form': form})

@login_required
def agregar_al_carrito(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id)
    cantidad = int(request.POST.get('cantidad', 1))
    
    # Verificar si el producto ya está en el carrito
    carrito_item, created = Carrito.objects.get_or_create(
        usuario=request.user,
        producto=producto,
        defaults={'cantidad': cantidad}
    )
    
    if not created:
        carrito_item.cantidad += cantidad
        carrito_item.save()
    
    messages.success(request, f'{cantidad} x {producto.nombre} agregado al carrito')
    return redirect('carrito')

@login_required
def carrito(request):
    carrito_items = Carrito.objects.filter(usuario=request.user)
    total = sum(item.producto.precio * item.cantidad for item in carrito_items)
    
    if request.method == 'POST':
        # Actualizar cantidades
        for item in carrito_items:
            nueva_cantidad = request.POST.get(f'cantidad_{item.id}')
            if nueva_cantidad:
                item.cantidad = int(nueva_cantidad)
                item.save()
        
        # Eliminar items
        eliminar_ids = request.POST.getlist('eliminar')
        if eliminar_ids:
            Carrito.objects.filter(id__in=eliminar_ids, usuario=request.user).delete()
            messages.success(request, 'Productos eliminados del carrito')
            return redirect('carrito')
    
    return render(request, 'carrito.html', {
        'carrito_items': carrito_items,
        'total': total
    })

@login_required
def eliminar_del_carrito(request, item_id):
    carrito_item = get_object_or_404(Carrito, id=item_id, usuario=request.user)
    producto_nombre = carrito_item.producto.nombre
    carrito_item.delete()
    messages.success(request, f'{producto_nombre} eliminado del carrito')
    return redirect('carrito')

@login_required
@transaction.atomic
def procesar_pago(request):
    carrito_items = Carrito.objects.filter(usuario=request.user)
    
    if not carrito_items:
        messages.error(request, 'Tu carrito está vacío')
        return redirect('carrito')
    
    # Obtener la información de envío más reciente del usuario
    info_envio = InformacionPedido.objects.filter(usuario=request.user).last()
    
    if not info_envio:
        messages.error(request, 'Por favor completa tu información de envío primero')
        return redirect('crear_cuenta2')
    
    # Crear el pedido
    total = sum(item.producto.precio * item.cantidad for item in carrito_items)
    pedido = Pedido.objects.create(
        usuario=request.user,
        informacion_pedido=info_envio,
        total=total
    )
    
    # Crear los detalles del pedido
    for item in carrito_items:
        DetallePedido.objects.create(
            pedido=pedido,
            producto=item.producto,
            cantidad=item.cantidad,
            precio_unitario=item.producto.precio
        )
    
    # Vaciar el carrito
    carrito_items.delete()
    
    messages.success(request, f'¡Pedido #{pedido.id} procesado exitosamente! Total: ${total:.2f} MXN')
    return redirect('index')