# Laravel · Controladores

[Descargar PDF](pdf/controladores.pdf)

## ¿Por qué controladores?

Hasta ahora definíamos las rutas con una función anónima. Sirve para aprender Blade, pero deja `routes/web.php` con demasiadas responsabilidades: reconocer la URL, guardar los datos, elegir la vista y preparar la información para la plantilla.

``` php
Route::get('/products', function () use ($products) {
    return view('catalog.products.index', compact('products'));
});
```

!!! note "Una ruta no es un controlador"
    La **ruta** identifica la petición y la dirige a una acción. El **controlador** contiene esa acción y coordina las piezas que generan la respuesta.

**Petición → Ruta → Controlador → Modelo → Base de datos**

Un controlador puede recibir la petición, pedir datos a un modelo, elegir una vista y pasarle datos, devolver una redirección o una respuesta HTTP, y coordinar servicios. Además, las rutas con *closure* no se pueden cachear con `php artisan route:cache`; las que apuntan a un controlador, sí.

## Crear un controlador

Los controladores viven en `app/Http/Controllers` y su nombre lleva el sufijo `Controller`.

| Comando                                        | Resultado                             |
|------------------------------------------------|---------------------------------------|
| `php artisan make:controller PruebaController` | Clase vacía                           |
| `... PruebaController -i`                      | Un único método `__invoke`            |
| `... LibroController -r`                       | Controlador de recursos con 7 métodos |

### Controlador de un solo método

Laravel ejecuta `__invoke` cuando la ruta apunta a la clase. Es útil para acciones simples y aisladas.

``` php
class PruebaController extends Controller
{
    public function __invoke(Request $request)
    {
        $libros = [
            ['titulo' => 'El juego de Ender',       'autor' => 'Orson Scott Card'],
            ['titulo' => 'La tabla de Flandes',     'autor' => 'Arturo Pérez-Reverte'],
            ['titulo' => 'La historia interminable','autor' => 'Michael Ende'],
        ];
        return view('listado', compact('libros'));
    }
}

// routes/web.php (se pasa la clase, sin array)
Route::get('prueba', PruebaController::class)->name('prueba');
```

### Controlador de recursos

Lo normal es que una entidad necesite varias acciones. La opción `-r` prepara los métodos habituales, vacíos para rellenarlos después.

| Método    | Qué hace                                      |
|-----------|-----------------------------------------------|
| `index`   | Listado de elementos                          |
| `create`  | Formulario de alta                            |
| `store`   | Guarda en la BD lo enviado por ese formulario |
| `show`    | Muestra un elemento por su id                 |
| `edit`    | Formulario de edición                         |
| `update`  | Actualiza en la BD el recurso editado         |
| `destroy` | Elimina un recurso por su id                  |

``` php
public function index()
{
    $libros = [ /* ...el array de antes... */ ];
    return view('listado', compact('libros'));
}

public function show(string $id)
{
    return "Mostrando ficha de libro $id";
}

// routes/web.php, escritas a mano
Route::get('libros',      [LibroController::class, 'index']);
Route::get('libros/{id}', [LibroController::class, 'show']);
```

## Unificar todas las rutas de un controlador

Escribir a mano una ruta por cada método es tedioso. El método `resource` de `Route` sustituye a `get` y agrupa todas las rutas del controlador en una sola línea: le indicas el nombre base de la ruta y el controlador que se encarga de ella, y genera las siete rutas de una vez:

``` php
Route::resource('libros', LibroController::class);
```

| Verbo     | URI                    | Método    | Nombre           |
|-----------|------------------------|-----------|------------------|
| GET       | `/libros`              | `index`   | `libros.index`   |
| GET       | `/libros/create`       | `create`  | `libros.create`  |
| POST      | `/libros`              | `store`   | `libros.store`   |
| GET       | `/libros/{libro}`      | `show`    | `libros.show`    |
| GET       | `/libros/{libro}/edit` | `edit`    | `libros.edit`    |
| PUT/PATCH | `/libros/{libro}`      | `update`  | `libros.update`  |
| DELETE    | `/libros/{libro}`      | `destroy` | `libros.destroy` |

!!! warning "Solo los siete métodos estándar"
    Los métodos con otros nombres que añadas al controlador no tienen ruta. Decláralas aparte y *antes* del `resource`, para que `{libro}` no las capture.

``` php
Route::resource('libros', LibroController::class)->only(['index', 'show']);
Route::resource('libros', LibroController::class)->except(['update', 'edit']);
Route::resource('libros', LibroController::class)->only(['index','show','create','edit']);
```

Con la última línea funcionan `/libros`, `/libros/3`, `/libros/create` y `/libros/3/edit`. Para ver todas las rutas de la aplicación:

``` bash
php artisan route:list
```

## El circuito MVC con `User`

### Migración

``` php
Schema::create('users', function (Blueprint $table) {
    $table->id();
    $table->string('name');
    $table->string('email')->unique();
    $table->string('password');
    $table->unsignedTinyInteger('age')->default(18);
    $table->string('address')->nullable();
    $table->string('zip_code', 5)->nullable();
    $table->rememberToken();
    $table->timestamps();
});
```

!!! tip "Dos decisiones de diseño"
    El código postal es texto: en España hay códigos como `08001` y un entero perdería el cero. Los nombres de columna van en `snake_case`.

### Modelo, controlador y ruta

``` php
// app/Models/User.php
protected $fillable = ['name','email','password','age','address','zip_code'];

// php artisan make:controller UserController -r
public function index()
{
    $usuarios = [
        (object) ['name' => 'Juan',  'age' => 25],
        (object) ['name' => 'María', 'age' => 17],
        (object) ['name' => 'Pedro', 'age' => 65],
    ];
    return view('users.index', compact('usuarios'));
}

// routes/web.php
Route::get('/users', [UserController::class, 'index'])->name('users.index');
```

!!! danger "Los nombres de ruta deben coincidir"
    Si la ruta se llama `users.index`, el `redirect()->route()` debe usar ese mismo nombre. Con `user.index` Laravel lanza `RouteNotFoundException`.

### Vista con `@switch`

``` blade
@extends('landing.layout.landing')
@section('title', 'Usuarios')
@section('content')
  @foreach ($usuarios as $usuario)
    @switch(true)
      @case($usuario->age < 18)
        <p>{{ $usuario->name }} es menor de edad.</p>
        @break
      @case($usuario->age <= 65)
        <p>{{ $usuario->name }} es adulto.</p>
        @break
      @default
        <p>{{ $usuario->name }} es jubilado.</p>
    @endswitch
  @endforeach
@endsection
```

Los `@case` se evalúan en orden, así que el segundo no necesita repetir `>= 18`.

## Eloquent: leer y consultar

### Recuperar datos

``` php
use App\Models\User;

public function index()
{
    $usuarios = User::all();   // SELECT * FROM users;  (User::get() es equivalente)
    return view('users.index', compact('usuarios'));
}
```

Ambos métodos devuelven una colección que Blade puede recorrer con `@foreach`.

### Consultas con `where`

``` php
User::where('age', '>=', 18)->get();
User::where('age', '>=', 18)->where('zip_code', '28080')->get();   // AND
```

Operadores: `=`, `!=` (o `<>`), `>`, `>=`, `<`, `<=`, `LIKE`, `NOT LIKE`.

| Método                                | Ejemplo                                                    |
|---------------------------------------|------------------------------------------------------------|
| `whereBetween`                        | `User::whereBetween('age', [18, 30])->get();`              |
| `whereIn`                             | `User::whereIn('zip_code', ['28080','28081'])->get();`     |
| `orWhere`                             | `User::where('age','<',18)->orWhere('age','>',65)->get();` |
| `whereNull` / `whereNotNull`          | `User::whereNull('address')->get();`                       |
| `whereDate`, `whereMonth`, `whereDay` | `User::whereMonth('created_at', 10)->get();`               |
| `orderBy`                             | `User::orderBy('name')->get();`                            |
| `first`                               | `User::orderBy('name')->first();`                          |
| `find`                                | `User::find(1);` (devuelve `null` si no existe)            |
| `findOrFail`                          | `User::findOrFail(1);` (lanza excepción y responde 404)    |

!!! warning "Cuidado al mezclar AND y OR"
    `where(A)->where(B)->orWhere(C)` significa `(A AND B) OR C`. Para `A AND (B OR C)`, agrupa con una función:

``` php
User::where('zip_code', '28080')
    ->where(function ($q) {
        $q->where('age', '>=', 18)->orWhere('name', 'like', 'Juan%');
    })->get();
```

## Ampliación: validar, enlazar modelos y paginar

### Validar en `store()`

``` php
public function store(Request $request)
{
    $datos = $request->validate([
        'name'     => ['required', 'string', 'max:255'],
        'email'    => ['required', 'email', 'unique:users,email'],
        'password' => ['required', 'min:8'],
        'age'      => ['required', 'integer', 'min:0', 'max:120'],
        'zip_code' => ['nullable', 'digits:5'],
    ]);

    User::create($datos);
    return redirect()->route('users.index')->with('mensaje', 'Usuario creado');
}
```

!!! warning "Evita create($request->all())"
    `$fillable` te protege, pero es mejor guardar solo lo que has validado. Si las reglas crecen, muévelas a una clase con `php artisan make:request StoreUserRequest`.

La contraseña se cifra sola gracias al *cast* `'password' => 'hashed'` de los modelos `User` recientes. Si tu modelo no lo tiene, usa `Hash::make($datos['password'])`, que cifra con el algoritmo de `config/hashing.php` (por defecto bcrypt).

### Route model binding

Si el parámetro del método lleva tipo de modelo y su nombre coincide con el de la ruta, Laravel busca el registro por ti y responde 404 si no existe.

``` php
// Route::resource('users', UserController::class) define {user}
public function show(User $user)
{
    return view('users.show', compact('user'));
}
```

### Paginar

``` blade
$usuarios = User::orderBy('name')->paginate(10);
// en la vista: {{ $usuarios->links() }}
```

## Inyección de dependencias, respuestas y redirecciones

La inyección de dependencias es el mecanismo por el que el framework entrega recursos a los componentes que los necesitan. Ya la usas: si un método declara un parámetro `Request`, Laravel lee el tipo y le pasa la petición del cliente.

### Respuestas

`response()` admite el contenido, el código HTTP (por defecto 200) y un array de cabeceras (por defecto vacío).

``` text
return response('Mensaje de respuesta', 201);
```

### Redirecciones

``` php
return redirect('/');                 // a una URL
return redirect()->route('inicio');   // a una ruta con nombre
return back();                        // a la página anterior

return redirect()->route('inicio')->with('mensaje', 'Mensaje enviado correctamente');
```

Los datos de `with()` son *flash*: solo duran hasta la siguiente petición. En la vista:

``` blade
@if (session()->has('mensaje'))
    <div class="alert">{{ session('mensaje') }}</div>
@endif
```

!!! danger "Devuelve siempre la redirección"
    Dentro de un método de controlador, `redirect()` sin `return` no hace nada. Lo mismo vale para `response()`.

## Práctica: controladores y rutas con la tabla `employees`

### Objetivo de la actividad

Ampliar el circuito MVC trabajando con la tabla `employees`. Implementarás rutas y un controlador que devuelvan listados ordenados y filtrados, y mostrarás los datos en una vista Blade mediante una tabla HTML con columnas homogéneas.

Al finalizar, serás capaz de:

- Definir rutas que invocan métodos de un controlador.
- Devolver listados ordenados por diferentes criterios.
- Aplicar filtros sobre consultas de Eloquent.
- Presentar los datos en una vista con una tabla HTML clara y consistente.

### Requisitos previos

**Base de datos:** acceso a la base `laravel`.

**Tabla `employees`** con esta estructura (la crearás con migraciones en los pasos siguientes):

| Campo            | Tipo        | Restricciones                               |
|------------------|-------------|---------------------------------------------|
| `emp_id`         | integer     | Clave primaria, no autoincremental, no nulo |
| `emp_firstname`  | string(100) | No nulo                                     |
| `emp_lastname`   | string(100) | No nulo                                     |
| `emp_birth_date` | date        | No nulo                                     |
| `emp_hire_date`  | date        | No nulo                                     |
| `salary`         | float       | Puede ser nulo                              |
| `created_at`     | timestamp   | Automático                                  |
| `updated_at`     | timestamp   | Automático                                  |

**Modelo `Employee`** configurado y operativo (lo crearás en los pasos siguientes): tabla, clave primaria, tipos y asignación masiva coherentes con la estructura anterior.

### 1. Crear la migración inicial de employees

El primer paso será crear una migración que defina la tabla `employees`, encargada de almacenar los datos básicos de los empleados.

1.  Accede al entorno PHP del proyecto (contenedor o terminal). Si trabajas con Docker, entra al contenedor de PHP con el comando correspondiente.
2.  Crea una nueva migración con el comando de Artisan para generar la estructura base. Llámala `create_employees_table`.
3.  Abre el archivo de migración generado y define estos campos:

| Campo                      | Tipo de dato | Restricciones / Descripción                   |
|----------------------------|--------------|-----------------------------------------------|
| `emp_id`                   | integer      | Clave primaria. No autoincremental.           |
| `emp_firstname`            | string(100)  | Nombre del empleado. No nulo.                 |
| `emp_lastname`             | string(100)  | Apellidos del empleado. No nulo.              |
| `emp_birth_date`           | date         | Fecha de nacimiento. No nulo.                 |
| `emp_hire_date`            | date         | Fecha de contratación. No nulo.               |
| `created_at`, `updated_at` | timestamp    | Generados automáticamente con `timestamps()`. |

4.  Guarda los cambios y ejecuta la migración para crear la tabla en la base de datos. Si todo es correcto, Laravel mostrará un mensaje confirmando la creación.
5.  Comprueba en tu herramienta de gestión de base de datos (DBeaver, Adminer o similar) que la tabla `employees` se ha creado correctamente.

### 2. Crear una segunda migración para añadir un nuevo campo

Ahora crearás una nueva migración que modifique la tabla existente y añada un campo adicional llamado `salary`.

1.  Genera una nueva migración con el comando de Artisan que permite alterar una tabla existente. Llámala `add_salary_to_employees_table`.
2.  Edita el archivo de migración para añadir el campo `salary` después de la fecha de contratación. Este campo representará el salario del empleado.

| Campo    | Tipo de dato | Restricciones / Descripción                           |
|----------|--------------|-------------------------------------------------------|
| `salary` | float        | Campo numérico que puede contener decimales. No nulo. |

3.  Ejecuta la migración para aplicar el cambio. Verifica que el nuevo campo aparece correctamente en la tabla `employees`.
4.  Comprueba en tu base de datos que el campo `salary` ha sido añadido en la posición adecuada.

### 3. Crear el modelo Employee

Una vez definida la estructura de la tabla, crearás un modelo Eloquent que represente la entidad `Employee`. El modelo permite interactuar con la base de datos con las herramientas de Eloquent en lugar de escribir consultas SQL manuales.

1.  Usa el comando de Artisan para generar un modelo llamado `Employee`.
2.  Abre el archivo del modelo, en `app/Models/Employee.php`.
3.  Configura estas propiedades:

| Propiedad       | Descripción                                                                                                                            |
|-----------------|----------------------------------------------------------------------------------------------------------------------------------------|
| `$table`        | Nombre de la tabla (`employees`).                                                                                                      |
| `$primaryKey`   | Campo usado como clave primaria (`emp_id`).                                                                                            |
| `$incrementing` | Si la clave es autoincremental (`false` en este caso).                                                                                 |
| `$keyType`      | Tipo de la clave primaria (`int`).                                                                                                     |
| `$fillable`     | Campos que se pueden asignar de forma masiva (`emp_id`, `emp_firstname`, `emp_lastname`, `emp_birth_date`, `emp_hire_date`, `salary`). |

4.  Guarda los cambios y asegúrate de que el modelo está correctamente configurado según la tabla creada.

### 4. Verificar el funcionamiento del modelo

Para comprobar que el modelo funciona, crearás una ruta temporal que inserte un nuevo registro en la tabla `employees`.

1.  Abre el archivo `routes/web.php` del proyecto.
2.  Crea una ruta `crear-empleado` que apunte a una función anónima. Dentro de ella, usa el modelo `Employee` para crear un registro de prueba.
3.  Introduce datos ficticios para un empleado (por ejemplo, nombre, apellidos, fecha de nacimiento, fecha de contratación y salario).
4.  Guarda los cambios y accede desde el navegador a la URL que hayas definido para la ruta.
5.  Comprueba en la base de datos que se ha insertado correctamente un nuevo registro.

### 5. Comprobaciones finales

Para completar esta parte, realiza estas verificaciones:

- Confirma que existen dos migraciones en `database/migrations` y que ambas se han ejecutado correctamente. Puedes usar el comando que muestra el estado de las migraciones.
- Comprueba en la base de datos que la tabla `employees` contiene todos los campos definidos.
- Verifica que el modelo `Employee` está asociado con la tabla y permite insertar datos sin errores.
- Si lo deseas, añade capturas de pantalla de los resultados para documentar tu práctica.

### Datos de prueba

En los recursos de esta actividad hay un fichero <a href="https://jbeteta-ies.github.io/2025_Laravel_32/content/T05/resources/employees.sql" target="_blank" rel="noopener"><code>employees.sql</code></a> con 100 empleados ficticios para importar en la tabla `employees`.

!!! note "Importar datos de prueba"
    Lo más rápido es usar una extensión de VS Code como *SQLTools* o *MySQL* para conectarte a la base de datos y ejecutar el script SQL.
