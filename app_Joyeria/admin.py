from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Usuario, Categoria, Producto, InformacionPedido, Carrito, Pedido, DetallePedido, Empleado

@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    list_display = ('username', 'email', 'nombre_real', 'telefono')
    fieldsets = UserAdmin.fieldsets + (
        ('Información adicional', {
            'fields': ('telefono', 'nombre_real', 'direccion', 'genero', 'fecha_nacimiento')
        }),
    )

@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('nombre',)

@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'categoria', 'precio')
    list_filter = ('categoria',)
    search_fields = ('nombre', 'descripcion')

@admin.register(InformacionPedido)
class InformacionPedidoAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'ciudad', 'colonia', 'calle', 'numero', 'cp')
    list_filter = ('ciudad',)
    search_fields = ('usuario__username', 'calle', 'colonia')

@admin.register(Carrito)
class CarritoAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'producto', 'cantidad', 'fecha_agregado')
    list_filter = ('fecha_agregado',)

class DetallePedidoInline(admin.TabularInline):
    model = DetallePedido
    extra = 0
    readonly_fields = ('subtotal',)
    
    def subtotal(self, obj):
        return obj.subtotal()
    subtotal.short_description = 'Subtotal'

@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ('id', 'usuario', 'estado', 'total', 'fecha_pedido')
    list_filter = ('estado', 'fecha_pedido')
    search_fields = ('usuario__username', 'id')
    readonly_fields = ('fecha_pedido', 'fecha_actualizacion')
    inlines = [DetallePedidoInline]
    
    fieldsets = (
        ('Información del Pedido', {
            'fields': ('usuario', 'informacion_pedido', 'estado', 'total')
        }),
        ('Fechas', {
            'fields': ('fecha_pedido', 'fecha_actualizacion')
        }),
    )

@admin.register(DetallePedido)
class DetallePedidoAdmin(admin.ModelAdmin):
    list_display = ('pedido', 'producto', 'cantidad', 'precio_unitario', 'subtotal')
    list_filter = ('pedido__estado',)
    
    def subtotal(self, obj):
        return obj.subtotal()
    subtotal.short_description = 'Subtotal'

@admin.register(Empleado)
class EmpleadoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'labor', 'sueldo', 'telefono')
    search_fields = ('nombre', 'curp', 'rfc')