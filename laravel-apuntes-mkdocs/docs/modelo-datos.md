# El modelo de datos en Laravel

[Descargar PDF](pdf/modelo-datos.pdf)

## Parámetros de conexión a la base de datos

Una vez vistas dos de las tres patas del patrón **MVC** (vistas y controladores), abordamos la tercera: el **modelo de datos**. Veremos cómo accede Laravel a la base de datos, cómo sincroniza los datos de la aplicación con los registros de las tablas y qué herramientas ofrece para manipularlos.

Lo primero es configurar la conexión. Los parámetros se definen en el archivo `.env`, que es propio de cada entorno y **no se sube a Git**:

| Variable | Significado |
|---|---|
| `DB_CONNECTION` | Tipo de SGBD |
| `DB_HOST` | Dirección o IP del SGBD (`127.0.0.1` en local) |
| `DB_PORT` | Puerto en el que escucha el SGBD |
| `DB_DATABASE` | Nombre de la base de datos |
| `DB_USERNAME` | Usuario para conectar |
| `DB_PASSWORD` | Contraseña del usuario |

Valores habituales de `DB_CONNECTION`:

| Id | SGBD | Puerto por defecto |
|---|---|---|
| `mysql` | MySQL / MariaDB | 3306 |
| `mariadb` | MariaDB (driver propio desde Laravel 11) | 3306 |
| `pgsql` | PostgreSQL | 5432 |
| `sqlsrv` | SQL Server | 1433 |
| `sqlite` | SQLite | no usa puerto |

!!! note "Nota"
    Oracle no viene incluido en Laravel: necesita un paquete externo (por ejemplo, `yajra/laravel-oci8`). Los proyectos nuevos de Laravel 11 o superior usan SQLite por defecto, así que para trabajar con MySQL hay que cambiar estas variables.


```ini
DB_CONNECTION=mysql
DB_HOST=127.0.0.1
DB_PORT=3306
DB_DATABASE=laravel
DB_USERNAME=root
DB_PASSWORD=
```

!!! tip "Consejo"
    - Si trabajas con Docker, `DB_HOST` suele ser el **nombre del servicio** de la base de datos (por ejemplo, `mysql`), no `127.0.0.1`.
    - Para comprobar que la conexión funciona: `php artisan migrate:status`.
    - Si cambias el `.env` y Laravel sigue usando los valores antiguos, ejecuta `php artisan config:clear`.


## Crear el modelo

La idea es crear **una clase por cada tabla** y operar con la tabla a través de esa clase. Se crea con Artisan, en singular y con mayúscula inicial:

```bash
php artisan make:model Libro
```

El modelo se ubica en `app/Models` y su estructura básica es:

```php
<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Factories\HasFactory;
use Illuminate\Database\Eloquent\Model;

class Libro extends Model
{
    use HasFactory;
}
```

El mismo comando puede generar más piezas a la vez con opciones:

| Opción | Crea además |
|---|---|
| `-m` | La migración de la tabla |
| `-f` | La factory |
| `-s` | El seeder |
| `-c` | El controlador (con `-r`, de recursos) |
| `-a` | Todo lo anterior |

### Nombre de la tabla

Laravel asocia el modelo a una tabla con el mismo nombre, en **plural inglés** y en minúsculas (`snake_case` si hay varias palabras): `Libro` → `libros`, `Employee` → `employees`, `BookCategory` → `book_categories`.

Si queremos otro nombre, se define la propiedad `$table`:

```php
class Libro extends Model
{
    protected $table = 'mislibros';
}
```

!!! warning "Aviso"
    Laravel pluraliza con las reglas del **inglés**. Con palabras españolas terminadas en consonante el resultado es incorrecto: `Autor` buscaría la tabla `autors` y `Ciudad`, `ciudads`. En esos casos hay que declarar `$table` (`'autores'`, `'ciudades'`).


### Un modelo con clave primaria propia: `Employee`

Por defecto Eloquent espera una clave primaria llamada `id`, de tipo entero y autoincremental, y las columnas `created_at` y `updated_at`. La tabla `employees` rompe la primera convención, así que el modelo debe indicarlo:

```php
class Employee extends Model
{
    protected $table = 'employees';
    protected $primaryKey = 'emp_id';
    public $incrementing = false;
    protected $keyType = 'int';

    protected $fillable = [
        'emp_id', 'emp_firstname', 'emp_lastname',
        'emp_birth_date', 'emp_hire_date', 'salary',
    ];

    protected $casts = [
        'emp_birth_date' => 'date',
        'emp_hire_date'  => 'date',
        'salary'         => 'float',
    ];
}
```

| Propiedad | Para qué sirve |
|---|---|
| `$table` | Nombre de la tabla |
| `$primaryKey` | Campo que actúa como clave primaria |
| `$incrementing` | `false` si la clave no es autoincremental |
| `$keyType` | Tipo de la clave primaria (`int` o `string`) |
| `$timestamps` | `false` si la tabla no tiene `created_at` y `updated_at` |
| `$fillable` | Campos que se pueden asignar en masa |
| `$casts` | Conversión de tipos al leer y escribir |

Con `$primaryKey` definido, `Employee::find(7)` busca por `emp_id`.

### Nomenclatura uniforme

Seguimos una nomenclatura coherente entre modelos, controladores y vistas. Para el modelo `Libro`:

- Controlador: `LibroController`.
- Vistas: carpeta `resources/views/libros`, con un archivo por método del controlador (`index.blade.php`, `show.blade.php`...).

!!! danger "Cuidado"
    No renombres el modelo `User` que trae Laravel (por ejemplo, a `Usuario`) sin más. Ese modelo extiende `Authenticatable`, no `Model`, y está registrado en `config/auth.php`. Si lo cambias, el sistema de autenticación deja de funcionar. Si lo necesitas, crea tu propio modelo con otro nombre.


## Primeros pasos con Eloquent

**Eloquent** es el ORM incorporado en Laravel. Un **ORM** (*Object Relational Mapping*) establece la relación entre los registros de una tabla y los objetos de una clase: los datos de la base de datos se convierten en objetos PHP y viceversa.

Además, Eloquent implementa el patrón **Active Record**: cada objeto sabe guardarse, modificarse y borrarse a sí mismo con métodos como `save()`, `update()` o `delete()`.

Aunque el modelo esté vacío, ya podemos usarlo en un controlador. Basta con importarlo con `use` y llamar a los métodos que hereda de `Model`:

```php
use App\Models\Libro;

class LibroController extends Controller
{
    public function index()
    {
        $libros = Libro::get();

        return view('libros.index', compact('libros'));
    }
}
```

## Realizar búsquedas

```php
$libros = Libro::all();                              // todos los registros
$libro  = Libro::find($id);                          // uno por clave primaria (o null)
$libro  = Libro::findOrFail($id);                    // uno por clave primaria (o error 404)
$libros = Libro::where('precio', '<', 10)->get();    // con condición
$libros = Libro::where('id', '>', 100)->take(10)->get();  // con límite de resultados
$libro  = Libro::where('titulo', 'El juego de Ender')->first();  // el primero que cumpla
$maxId  = Libro::max('id');                          // el mayor id existente
$total  = Libro::count();                            // número de registros
$titulos = Libro::pluck('titulo');                   // solo una columna
```

- `all()` equivale a `get()` sin condiciones.
- `find()` devuelve **un** modelo (o `null`); `get()` devuelve una **colección** de modelos.
- Se pueden combinar condiciones encadenando `where` (son un **AND**):

```php
$libros = Libro::where('precio', '<', 10)
               ->where('precio', '>', 5)
               ->get();
```

En la vista, la colección se recorre con `@forelse`, que además gestiona el caso de que esté vacía:

```blade
@forelse ($libros as $libro)
    <p>{{ $libro->titulo }}</p>
@empty
    <p>No hay libros.</p>
@endforelse
```

## QueryBuilder y SQL directo

El **QueryBuilder** tiene un nivel de abstracción menor que Eloquent: casi escribimos SQL, pero con métodos PHP. Se usa con la fachada `DB`, que hay que importar, y se indica la tabla:

```php
use Illuminate\Support\Facades\DB;

$empleados = DB::table('employees')->get();
$ana       = DB::table('employees')->where('emp_firstname', 'Ana')->first();
$lista     = DB::table('employees')
                 ->where('salary', '>=', 2000)
                 ->orderBy('emp_lastname')
                 ->get();
$max       = DB::table('employees')->max('salary');
$existe    = DB::table('employees')->where('emp_id', $id)->exists();
$nombres   = DB::table('employees')
                 ->select('emp_firstname', 'emp_lastname as apellido')
                 ->get();
```

Si hace falta, también se puede escribir SQL a mano. Los valores se pasan **siempre** como parámetros (`?`), nunca concatenados:

```php
$libros = DB::select('select * from libros where precio < ?', [10]);
```

!!! warning "Aviso"
    Ni `get()` ni `select()` devuelven un array: `get()` devuelve una colección de objetos `stdClass` y `first()`, un único objeto, o `null`. Se accede a sus propiedades como objetos (`$empleado->emp_firstname`). `DB::select()` sí devuelve un array de objetos. Sin ejecutar `get()` o `first()` al final, no se ejecuta la consulta.


### Eloquent o QueryBuilder

| | Eloquent | QueryBuilder |
|---|---|---|
| Resultado | Objetos del modelo | Objetos `stdClass` genéricos |
| Necesita modelo | Sí | No, solo el nombre de la tabla |
| Casts, `$fillable`, relaciones | Sí | No |
| Uso típico | El día a día de la aplicación | Consultas puntuales, informes, tablas sin modelo |

!!! info "Importante"
    **Ventajas del QueryBuilder sobre SQL escrito a mano**

    1. No hay que depurar errores de sintaxis SQL: se encadenan métodos PHP.
    2. Genera el SQL en el dialecto del gestor configurado, de modo que cambiar de SGBD requiere pocos o ningún cambio.
    3. Los valores se envían como parámetros enlazados (*bindings*), lo que protege frente a la inyección SQL. Esa protección desaparece si se concatenan variables en SQL crudo (`whereRaw`, `DB::select` con texto concatenado, etc.).


## Ordenar y paginar

### Ordenar

```php
$libros = Libro::orderBy('titulo')->get();            // ascendente (por defecto)
$libros = Libro::orderBy('titulo', 'DESC')->get();    // descendente
$libros = Libro::orderByDesc('titulo')->get();        // igual que la anterior
```

Para ordenar por varios criterios, se encadenan:

```php
$libros = Libro::orderBy('titulo')->orderBy('editorial')->get();
```

!!! warning "Aviso"
    `orderByAsc()` no existe. Para orden ascendente se usa `orderBy()`, y para descendente `orderByDesc()` (o `orderBy(campo, 'DESC')`).


### Paginar

Se indica con `paginate()` cuántos registros se quieren por página, **después** de las condiciones y de la ordenación:

```php
public function index()
{
    $libros = Libro::orderBy('titulo')->paginate(5);

    return view('libros.index', compact('libros'));
}
```

En la vista, `links()` muestra los botones de paginación donde se coloque:

```blade
@forelse ($libros as $libro)
    <p>{{ $libro->titulo }}</p>
@endforelse

{{ $libros->links() }}
```

- `->withQueryString()` conserva en los enlaces los parámetros de la URL (por ejemplo, un filtro o una búsqueda).
- `simplePaginate()` muestra solo «anterior» y «siguiente» y hace una consulta menos.

### Estilo de los botones

Desde Laravel 8, los botones de paginación usan por defecto el estilo de **Tailwind CSS**. Si el proyecto usa Bootstrap, hay que indicarlo en el método `boot` de `App\Providers\AppServiceProvider`, con su `use`:

```php
use Illuminate\Pagination\Paginator;

public function boot(): void
{
    Paginator::useBootstrapFive();     // o useBootstrapFour()
}
```

## Fichas de objetos individuales

Es habitual abrir la ficha de un elemento desde un listado. En la plantilla Blade:

```blade
@forelse ($libros as $libro)
    <li><a href="{{ route('libros.show', $libro) }}">{{ $libro->titulo }}</a></li>
@endforelse
```

A `route()` le pasamos como segundo parámetro el objeto de esa fila, y Laravel pone en el enlace su identificador. La ruta puede definirse a mano o como un paquete de recursos:

```php
Route::get('/libros/{libro}', [LibroController::class, 'show'])->name('libros.show');

Route::resource('libros', LibroController::class);   // genera todas las rutas
```

El método `show` obtiene los datos a partir del id:

```php
public function show($id)
{
    $libro = Libro::findOrFail($id);

    return view('libros.show', compact('libro'));
}
```

- Con `find()`, si el id no existe devuelve `null` y la vista falla. `findOrFail()` responde con un **error 404**, más apropiado. Se pueden personalizar esas páginas creando `resources/views/errors/404.blade.php`.
- Con **inyección de modelo**, Laravel hace la búsqueda y devuelve el 404 por nosotros:

```php
public function show(Libro $libro)
{
    return view('libros.show', compact('libro'));
}
```

!!! note "Nota"
    Si un método devuelve (`return`) directamente un modelo o un array, Laravel lo envía al navegador en formato JSON. Lo usaremos más adelante para definir servicios REST.


## Inserciones

Se crea una instancia, se rellenan sus atributos y se llama a `save()`, heredado de `Model`:

```php
$libro = new Libro();
$libro->titulo = 'El juego de Ender';
$libro->editorial = 'Ediciones B';
$libro->precio = 8.95;
$libro->save();
```

Como alternativa, `create()` inserta de una vez desde un array de datos y devuelve el modelo creado:

```php
$libro = Libro::create([
    'titulo'    => 'El juego de Ender',
    'editorial' => 'Ediciones B',
    'precio'    => 8.95,
]);
```

Para que `create()` funcione, el modelo debe declarar en `$fillable` los campos que se pueden asignar en masa. Es **obligatorio**, aunque queramos todos, para evitar inserciones malintencionadas (por ejemplo, alguien que añada campos al formulario para modificar datos inesperados). Si falta, Laravel lanza `MassAssignmentException`.

```php
class Libro extends Model
{
    protected $fillable = ['titulo', 'editorial', 'precio'];
}
```

Este código se suele poner en el método `store` del controlador, con los datos del formulario:

```php
public function store(Request $request)
{
    $datos = $request->validate([
        'titulo'    => ['required', 'string', 'max:255'],
        'editorial' => ['required', 'string', 'max:100'],
        'precio'    => ['required', 'numeric', 'min:0'],
    ]);

    Libro::create($datos);

    return redirect()->route('libros.index');
}
```

!!! warning "Aviso"
    `Libro::create($request->all())` guarda todo lo que llegue en la petición. `$fillable` filtra los campos no permitidos, pero es más seguro guardar solo lo que se ha validado, con `validate()` o `$request->validated()`.


## Modificaciones

La modificación se hace en dos pasos: encontrar el objeto (con `findOrFail`, por ejemplo) y cambiar sus propiedades, guardando con `save()`.

```php
$libro = Libro::findOrFail($id);
$libro->titulo = 'Otro título';
$libro->save();
```

También se puede usar `update()` con un array de datos, igual que `create()` y con el mismo requisito de `$fillable`:

```php
Libro::findOrFail($id)->update($datos);
```

Para modificar varios registros a la vez se encadena `update()` a una consulta (no se crean objetos ni se actualiza `updated_at` por modelo):

```php
Libro::where('editorial', 'Ediciones B')->update(['precio' => 9.95]);
```

Este código se suele poner en el método `update` del controlador, que recibe los datos del formulario de edición:

```php
public function update(Request $request, Libro $libro)
{
    $libro->update($request->validate([
        'titulo'    => ['required', 'string', 'max:255'],
        'editorial' => ['required', 'string', 'max:100'],
        'precio'    => ['required', 'numeric', 'min:0'],
    ]));

    return redirect()->route('libros.show', $libro);
}
```

### El formulario de edición

Al ejecutar `php artisan route:list` vemos que `libros.show` y `libros.update` tienen **la misma URI** (`libros/{libro}`) y se diferencian solo por el verbo HTTP: `GET` para mostrar y `PUT`/`PATCH` para actualizar. Como un formulario HTML solo envía `GET` o `POST`, hay que simular el verbo con `@method`:

```blade
<form action="{{ route('libros.update', $libro) }}" method="POST">
    @csrf
    @method('PUT')
    <!-- campos -->
</form>
```

## Borrados

Se busca el objeto con `findOrFail` y se llama a `delete()`:

```php
Libro::findOrFail($id)->delete();
```

Se hace en el método `destroy` del controlador. Después del borrado conviene **redirigir** al listado, no devolver la vista directamente: así, recargar la página no repite la petición de borrado.

```php
public function destroy(Libro $libro)
{
    $libro->delete();

    return redirect()->route('libros.index');
}
```

### Borrar desde las vistas

Lo normal es borrar con un botón o un enlace «Borrar». Pero un enlace así no funciona:

```blade
<a href="{{ route('libros.destroy', $libro) }}">Borrar</a>
```

Genera la URL `/libros/3` y un enlace envía una petición `GET`, que llevaría a la **ficha** del libro 3, no al borrado. El borrado debe hacerse siempre desde un formulario, indicando con `@method` que es una petición `DELETE`:

```blade
<form action="{{ route('libros.destroy', $libro) }}" method="POST"
      onsubmit="return confirm('¿Borrar este libro?')">
    @csrf
    @method('DELETE')
    <button type="submit">Borrar</button>
</form>
```

!!! note "Nota"
    `@csrf` protege el formulario frente a ataques *Cross-Site Request Forgery*: peticiones que otra web hace enviar a tu navegador aprovechando que tienes la sesión abierta en la nuestra. Lo veremos con más detalle al hablar de formularios.


### Borrado lógico

A veces no conviene eliminar el registro. Con el trait `SoftDeletes` el borrado marca una fecha en una columna `deleted_at` y las consultas normales dejan de mostrar ese registro:

```php
use Illuminate\Database\Eloquent\SoftDeletes;

class Libro extends Model
{
    use SoftDeletes;
}
```

La migración debe incluir `$table->softDeletes();`. Con `withTrashed()` se consultan también los borrados y con `restore()` se recuperan.

## Ejercicios

Los ejercicios usan la tabla `employees` y el modelo `Employee` de la práctica de controladores.

1. Configura el `.env` para la base `laravel` y comprueba la conexión con `php artisan migrate:status`. Después, abre `php artisan tinker` y prueba `Employee::count()` y `Employee::find(1)`. ¿Qué cambia si quitas `$primaryKey` del modelo?
2. En un `EmployeeController`, crea el método `index` con la lista de empleados ordenada por `emp_lastname` y `emp_firstname`, paginada de 10 en 10, y muéstrala en una tabla con `links()`. Después, cambia el estilo de la paginación a Bootstrap.
3. Obtén con Eloquent los empleados con `salary` entre 1.500 y 2.500, y los contratados después del 1 de enero de 2015. Comprueba el SQL que se genera con `->toSql()`.
4. Resuelve la misma consulta del ejercicio 3 con `DB::table('employees')` y compara el tipo de objetos que devuelve cada versión.
5. Crea el método `show` con `findOrFail` y prueba con un `emp_id` que no exista. Después, cámbialo por inyección de modelo (`Employee $employee`) y comprueba que sigue funcionando con la clave `emp_id`.
6. Implementa `store`, `update` y `destroy` para `Employee`, con validación de los campos y redirección al listado. Recuerda que `emp_id` no es autoincremental: debe venir en el formulario.
7. Haz que el borrado se pida desde un formulario con `@method('DELETE')` y confirmación. ¿Qué ocurre si lo cambias por un enlace?
8. Reto: calcula con Eloquent el salario medio (`avg`), el máximo (`max`) y el total de empleados (`count`), y muéstralos en una vista de estadísticas.
