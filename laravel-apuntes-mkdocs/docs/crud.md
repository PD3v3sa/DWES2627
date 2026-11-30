# Desarrollo de un CRUD en Laravel

[Descargar PDF](pdf/crud.pdf)

## ¿Qué es un CRUD?

CRUD son las cuatro operaciones básicas de casi cualquier aplicación que gestiona datos:

- **Create (Crear):** insertar nuevos datos.
- **Read (Leer):** consultar y visualizar datos.
- **Update (Actualizar):** modificar datos existentes.
- **Delete (Eliminar):** borrar datos.

Dominarlo es básico para cualquier programador web, y nos sirve para ver cómo interactúan Modelos, Controladores y Vistas, y para aprender cómo funcionan los **formularios** en Laravel.

Construiremos un CRUD de notas con estas rutas:

| Operación | Verbo HTTP | Ruta | Método | Devuelve |
|---|---|---|---|---|
| Listar | GET | `/` | `index` | Vista del listado |
| Formulario de alta | GET | `/note/create` | `create` | Vista del formulario |
| Guardar | POST | `/note/store` | `store` | Redirección |
| Ver una nota | GET | `/note/show/{note}` | `show` | Vista de detalle |
| Formulario de edición | GET | `/note/edit/{note}` | `edit` | Vista del formulario |
| Actualizar | PUT | `/note/update/{note}` | `update` | Redirección |
| Eliminar | DELETE | `/note/destroy/{note}` | `destroy` | Redirección |

## Rutas dinámicas

### Parámetros en la URL

Una ruta puede aceptar parámetros, de modo que una misma ruta atienda peticiones distintas. Es como una función: el nombre de la ruta es el nombre de la función y los parámetros son sus argumentos.

```php
Route::get('/nota/{id}', function ($id) {
    return "Mostrando la nota con ID: $id";
});

Route::get('/usuario/{id}/nota/{nota_id}', function ($id, $nota_id) {
    return "Usuario $id - Nota $nota_id";
});
```

Si accedemos a `http://localhost:8080/nota/5`, veremos «Mostrando la nota con ID: 5».

!!! info "Importante"
    Laravel pasa los parámetros de la URL a la función **por posición**, en el orden en que aparecen. Los nombres de las variables de la función no tienen que coincidir con los de la ruta (salvo en la inyección de modelos, que veremos más adelante).


### Parámetros opcionales

Se marcan con `?` y la función debe darles un valor por defecto. Un parámetro opcional debe ser el **último** de la URL.

```php
Route::get('/saludo/{nombre?}', function ($nombre = 'Invitado') {
    return "Hola, $nombre";
});
```

`/saludo/Laura` muestra «Hola, Laura» y `/saludo` muestra «Hola, Invitado».

### Restringir un parámetro

Para que `{id}` solo acepte números, se añade una restricción:

```php
Route::get('/nota/{id}', function ($id) {
    return "Nota ID: $id";
})->whereNumber('id');
```

### El orden de las rutas importa

Laravel evalúa las rutas en el orden en que se definen y usa la primera que coincide.

```php
Route::get('/nota/nueva', fn () => 'Crear nueva nota');   // primero la fija
Route::get('/nota/{id}', fn ($id) => "Nota ID: $id");     // después la dinámica
```

Si se invierte el orden, Laravel interpretaría `nueva` como un ID.

!!! tip "Consejo"
    Define siempre las rutas fijas antes que las que llevan parámetros: de las más específicas a las más generales.


## Preparar el proyecto

### Migración y modelo

Usaremos una tabla `notes`:

| Campo | Tipo |
|---|---|
| `id` | Entero, autoincremental |
| `title` | String |
| `description` | Text |
| `date` | Date |
| `done` | Boolean |

Con un solo comando se crean el modelo y la migración (con `-c` también el controlador):

```bash
php artisan make:model Note -m
```

Edita `database/migrations/xxxx_xx_xx_create_notes_table.php`:

```php
<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('notes', function (Blueprint $table) {
            $table->id();
            $table->string('title');
            $table->text('description');
            $table->date('date');
            $table->boolean('done')->default(false);
            $table->timestamps();
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('notes');
    }
};
```

Y ejecútala:

```bash
php artisan migrate
```

!!! note "Nota"
    Si necesitas empezar de cero, `php artisan migrate:fresh` borra todas las tablas y vuelve a ejecutar las migraciones. `migrate:reset` solo **revierte** las migraciones (ejecuta sus métodos `down`) y no elimina ningún archivo.


### El modelo `Note`

```php
<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class Note extends Model
{
    protected $fillable = ['title', 'description', 'date', 'done'];

    protected $casts = [
        'date' => 'date',
        'done' => 'boolean',
    ];
}
```

- `$fillable`: campos que se pueden asignar en masa (con `create()` o `update()`).
- `$casts`: convierte los valores al leerlos. Con `'date' => 'date'` el campo es un objeto Carbon (`$note->date->format('d/m/Y')`) y con `'done' => 'boolean'` obtenemos `true`/`false`.

!!! warning "Aviso"
    Usa `$fillable` **o** `$guarded`, no los dos a la vez: `$guarded` es la lista contraria (campos prohibidos) y combinarlos solo genera confusión.


### El controlador y la primera ruta

```bash
php artisan make:controller NoteController
```

Para ver el circuito completo, empezamos con un método `show` que solo muestra el ID recibido:

```php
public function show($id)
{
    return view('notes.show', compact('id'));
}
```

```php
use App\Http\Controllers\NoteController;

Route::get('/note/{id}', [NoteController::class, 'show']);
```

```blade
<h1>Detalle de Nota</h1>
<p>El ID de la nota es: {{ $id }}</p>
```

Accediendo a `/note/5` veremos «El ID de la nota es: 5».

!!! note "Nota"
    Este `show` y su ruta son solo de prueba: más adelante los sustituiremos por la versión definitiva, que busca la nota en la base de datos.


### La función `compact()`

`compact('variable')` crea el array `['variable' => $variable]` que se pasa a la vista. Solo sirve cuando la clave coincide con el nombre de la variable.

## Listar las notas

### Ruta y método `index`

```php
Route::get('/', [NoteController::class, 'index'])->name('note.index');
```

```php
use App\Models\Note;

public function index()
{
    $notes = Note::orderByDesc('date')->get();

    return view('notes.index', compact('notes'));
}
```

### Layout base

`resources/views/layouts/app.blade.php`:

```blade
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>@yield('title')</title>
</head>
<body>
    <header>
        <h1>Mi Aplicación de Notas</h1>
        <nav>
            <a href="{{ route('note.index') }}">Inicio</a> |
            <a href="{{ route('note.create') }}">Crear Nota</a>
        </nav>
    </header>
    <main>
        @if (session('status'))
            <p><strong>{{ session('status') }}</strong></p>
        @endif

        @yield('content')
    </main>
</body>
</html>
```

El bloque `@if (session('status'))` mostrará los mensajes que enviemos con `->with('status', '...')` tras crear, editar o eliminar.

### Vista del listado

`resources/views/notes/index.blade.php`. `@foreach` recorre una colección pero no gestiona el caso de que esté vacía; `@forelse` sí, con su bloque `@empty`.

```blade
@extends('layouts.app')

@section('title', 'Listado de Notas')

@section('content')
    <h2>Listado de Notas</h2>

    @forelse ($notes as $note)
        <div>
            <h3>
                <a href="{{ route('note.show', $note) }}">{{ $note->title }}</a>
            </h3>
            <p>{{ $note->description }}</p>
            <small>{{ $note->date->format('d/m/Y') }}</small>

            <div>
                <a href="{{ route('note.edit', $note) }}">Editar</a>

                <form action="{{ route('note.destroy', $note) }}" method="POST"
                      style="display:inline"
                      onsubmit="return confirm('¿Eliminar esta nota?')">
                    @csrf
                    @method('DELETE')
                    <button type="submit">Eliminar</button>
                </form>
            </div>
        </div>
    @empty
        <p>No hay notas disponibles.</p>
    @endforelse
@endsection
```

Este listado adelanta dos directivas que veremos enseguida:

- `@method('DELETE')`: los formularios HTML solo permiten `GET` y `POST`, así que esta directiva simula el método `DELETE`.
- `@csrf`: protege el formulario contra ataques CSRF.

!!! note "Nota"
    A `route()` se le puede pasar el modelo directamente (`route('note.show', $note)`): Laravel usa su clave primaria para rellenar `{note}`.


## Crear una nota

Necesitamos tres piezas para mostrar el formulario y dos más para guardarlo.

### Ruta, método y vista del formulario

```php
Route::get('/note/create', [NoteController::class, 'create'])->name('note.create');
```

```php
public function create()
{
    return view('notes.create');
}
```

`resources/views/notes/create.blade.php`:

```blade
@extends('layouts.app')

@section('title', 'Crear Nueva Nota')

@section('content')
    <h2>Crear Nota</h2>

    <form action="{{ route('note.store') }}" method="POST">
        @csrf

        <label for="title">Título:</label>
        <input id="title" type="text" name="title" value="{{ old('title') }}" required>
        @error('title') <p>{{ $message }}</p> @enderror

        <label for="description">Descripción:</label>
        <textarea id="description" name="description" required>{{ old('description') }}</textarea>
        @error('description') <p>{{ $message }}</p> @enderror

        <label for="date">Fecha:</label>
        <input id="date" type="date" name="date" value="{{ old('date') }}" required>
        @error('date') <p>{{ $message }}</p> @enderror

        <label for="done">Completada:</label>
        <input id="done" type="checkbox" name="done" value="1" @checked(old('done'))>

        <button type="submit">Guardar</button>
        <a href="{{ route('note.index') }}">Cancelar</a>
    </form>
@endsection
```

- `old('campo')` recupera lo que el usuario escribió si la validación falla, para no obligarle a rellenarlo todo de nuevo.
- `@error('campo')` muestra el mensaje de error de ese campo.

### Ruta y método `store`

```php
Route::post('/note/store', [NoteController::class, 'store'])->name('note.store');
```

Los atributos `required` del HTML solo ayudan al usuario: cualquiera puede saltárselos. **Hay que validar siempre en el servidor.**

```php
public function store(Request $request)
{
    $data = $request->validate([
        'title'       => ['required', 'string', 'max:255'],
        'description' => ['required', 'string'],
        'date'        => ['required', 'date'],
        'done'        => ['sometimes', 'boolean'],
    ]);
    $data['done'] = $request->boolean('done');

    Note::create($data);

    return redirect()->route('note.index')->with('status', 'Nota creada');
}
```

Si la validación falla, Laravel redirige automáticamente al formulario con los errores y los valores antiguos. Si pasa, `validate()` devuelve **solo** los campos validados.

También se puede guardar asignando campo a campo:

```php
$note = new Note();
$note->title = $data['title'];
$note->description = $data['description'];
$note->date = $data['date'];
$note->done = $data['done'];
$note->save();
```

!!! warning "Aviso"
    Evita `Note::create($request->all())`: guarda todo lo que llegue en la petición. Aunque `$fillable` te protege de los campos no permitidos, es mejor guardar solo lo validado.


### El problema de los checkbox

Un checkbox sin marcar **no se envía** en la petición: la clave `done` no existe. `$request->boolean('done')` devuelve `true` si el checkbox llegó marcado y `false` si no. En `store` el problema es menor, porque la columna tiene `default(false)`, pero en `update` es real: un campo que estaba a `true` nunca volvería a `false`.

### ¿Cómo funciona CSRF?

CSRF (*Cross-Site Request Forgery*) es un ataque en el que otra web hace que tu navegador envíe un formulario a nuestra aplicación sin que lo sepas.

1. Laravel genera un token único para cada sesión de usuario.
2. La directiva `@csrf` lo incluye como campo oculto **en los formularios donde la escribas**.
3. Al recibir el formulario, un middleware comprueba que el token coincide con el de la sesión.
4. Si falta o no coincide, Laravel responde con un error `419 (Page Expired)`.

## Editar y actualizar

### Ruta y método `edit`

```php
Route::get('/note/edit/{note}', [NoteController::class, 'edit'])->name('note.edit');
```

Hay dos formas de recibir la nota. La primera recibe el ID y la busca. `findOrFail` responde con un 404 si no existe.

```php
public function edit($id)
{
    $note = Note::findOrFail($id);

    return view('notes.edit', compact('note'));
}
```

La segunda usa **inyección de modelo**: si el parámetro de la función lleva el tipo `Note` y su nombre coincide con el de la ruta (`{note}`), Laravel busca la nota por nosotros y devuelve un 404 si no existe. Es la forma recomendada.

```php
public function edit(Note $note)
{
    return view('notes.edit', compact('note'));
}
```

### Simular `PUT` con `@method`

Un formulario HTML solo puede enviar `GET` o `POST`. La directiva `@method('PUT')` añade un campo oculto `_method=PUT`: el navegador envía un `POST` y Laravel lo trata como una petición `PUT`. Va dentro del formulario, junto a `@csrf`.

```blade
<form action="{{ route('note.update', $note) }}" method="POST">
    @csrf
    @method('PUT')
    <!-- campos -->
</form>
```

### Vista `resources/views/notes/edit.blade.php`

```blade
@extends('layouts.app')

@section('title', 'Editar Nota')

@section('content')
    <h2>Editar Nota</h2>

    <form action="{{ route('note.update', $note) }}" method="POST">
        @csrf
        @method('PUT')

        <label for="title">Título:</label>
        <input id="title" type="text" name="title" value="{{ old('title', $note->title) }}" required>
        @error('title') <p>{{ $message }}</p> @enderror

        <label for="description">Descripción:</label>
        <textarea id="description" name="description" required>{{ old('description', $note->description) }}</textarea>
        @error('description') <p>{{ $message }}</p> @enderror

        <label for="date">Fecha:</label>
        <input id="date" type="date" name="date"
               value="{{ old('date', $note->date->format('Y-m-d')) }}" required>
        @error('date') <p>{{ $message }}</p> @enderror

        <label for="done">Completada:</label>
        <input id="done" type="checkbox" name="done" value="1" @checked(old('done', $note->done))>

        <button type="submit">Actualizar</button>
        <a href="{{ route('note.index') }}">Cancelar</a>
    </form>
@endsection
```

!!! warning "Aviso"
    Un `<input type="date">` solo acepta el formato `Y-m-d`. Por eso se escribe `$note->date->format('Y-m-d')`: con el cast a fecha, imprimir `$note->date` directamente incluiría la hora y el campo aparecería vacío.


### Ruta y método `update`

```php
Route::put('/note/update/{note}', [NoteController::class, 'update'])->name('note.update');
```

```php
public function update(Request $request, Note $note)
{
    $data = $request->validate([
        'title'       => ['required', 'string', 'max:255'],
        'description' => ['required', 'string'],
        'date'        => ['required', 'date'],
        'done'        => ['sometimes', 'boolean'],
    ]);
    $data['done'] = $request->boolean('done');

    $note->update($data);

    return redirect()->route('note.index')->with('status', 'Nota actualizada');
}
```

Con la otra forma, la firma sería `update(Request $request, $id)` y la primera línea del cuerpo `$note = Note::findOrFail($id);`.

## Mostrar y eliminar

### Mostrar una nota

Sustituimos el `show` de prueba (y su ruta) por la versión definitiva:

```php
Route::get('/note/show/{note}', [NoteController::class, 'show'])->name('note.show');
```

```php
public function show(Note $note)
{
    return view('notes.show', compact('note'));
}
```

`resources/views/notes/show.blade.php`:

```blade
@extends('layouts.app')

@section('title', 'Detalle de Nota')

@section('content')
    <h2>{{ $note->title }}</h2>
    <p>{{ $note->description }}</p>
    <p>Fecha: {{ $note->date->format('d/m/Y') }}</p>
    <p>Estado: {{ $note->done ? 'Completada' : 'Pendiente' }}</p>
    <a href="{{ route('note.index') }}">Volver</a>
@endsection
```

### Eliminar una nota

```php
Route::delete('/note/destroy/{note}', [NoteController::class, 'destroy'])->name('note.destroy');
```

```php
public function destroy(Note $note)
{
    $note->delete();

    return redirect()->route('note.index')->with('status', 'Nota eliminada');
}
```

`delete()` elimina el registro de la base de datos. Con `findOrFail` sería igual que en `edit`: recibir `$id`, buscar la nota y llamar a `delete()`.

!!! danger "Cuidado"
    Borrar es irreversible. Por eso el formulario del listado pide confirmación con `onsubmit="return confirm(...)"`.


## Probar el CRUD

Al no usar CSS, el aspecto es muy básico; en un proyecto real habría que aplicar estilos. Comprueba cada operación:

1. **Listar:** accede a `/`.
2. **Crear:** pulsa «Crear Nota» (`/note/create`), rellena el formulario y envíalo a `/note/store`. Volverás al listado con la nota y los enlaces para editar y eliminar.
3. **Editar:** pulsa «Editar» (`/note/edit/{id}`), modifica los datos y envía el formulario a `/note/update/{id}`.
4. **Mostrar:** pulsa el título de una nota (`/note/show/{id}`) y después «Volver».
5. **Eliminar:** pulsa «Eliminar» y confirma. Se envía un `DELETE` a `/note/destroy/{id}`.
6. **Errores:** envía el formulario de alta con la fecha vacía o un título de más de 255 caracteres y comprueba los mensajes y los valores conservados. Prueba también `/note/show/9999` (404).

## Simplificar con Route::resource

Las siete rutas que hemos escrito a mano siguen una convención tan común que Laravel las genera con una sola línea. Con un controlador de recursos (`--resource`) y `--model=Note` la inyección de modelo ya viene escrita en los métodos:

```bash
php artisan make:controller NoteController --resource --model=Note
```

```php
Route::resource('notes', NoteController::class);
```

| Verbo | URI | Método | Nombre |
|---|---|---|---|
| GET | `/notes` | `index` | `notes.index` |
| GET | `/notes/create` | `create` | `notes.create` |
| POST | `/notes` | `store` | `notes.store` |
| GET | `/notes/{note}` | `show` | `notes.show` |
| GET | `/notes/{note}/edit` | `edit` | `notes.edit` |
| PUT/PATCH | `/notes/{note}` | `update` | `notes.update` |
| DELETE | `/notes/{note}` | `destroy` | `notes.destroy` |

Para migrar el CRUD, cambia en las vistas `note.` por `notes.` en todas las llamadas a `route()`. Con `->only([...])` o `->except([...])` se limitan las rutas generadas.

## Tipado en el controlador

Tipar los parámetros mejora la legibilidad y el control de errores. Tipar el retorno ayuda a Laravel y a las herramientas de análisis estático a comprobar que el método devuelve lo esperado.

| Tipo | Uso | Importación |
|---|---|---|
| `View` | Devolver vistas | `Illuminate\View\View` |
| `RedirectResponse` | Redirecciones | `Illuminate\Http\RedirectResponse` |
| `JsonResponse` | APIs | `Illuminate\Http\JsonResponse` |

El controlador completo, con los tipos importados y sin repetir las reglas de validación:

```php
<?php

namespace App\Http\Controllers;

use App\Models\Note;
use Illuminate\Http\RedirectResponse;
use Illuminate\Http\Request;
use Illuminate\View\View;

class NoteController extends Controller
{
    public function index(): View
    {
        $notes = Note::orderByDesc('date')->get();

        return view('notes.index', compact('notes'));
    }

    public function create(): View
    {
        return view('notes.create');
    }

    public function store(Request $request): RedirectResponse
    {
        Note::create($this->datos($request));

        return redirect()->route('note.index')->with('status', 'Nota creada');
    }

    public function show(Note $note): View
    {
        return view('notes.show', compact('note'));
    }

    public function edit(Note $note): View
    {
        return view('notes.edit', compact('note'));
    }

    public function update(Request $request, Note $note): RedirectResponse
    {
        $note->update($this->datos($request));

        return redirect()->route('note.index')->with('status', 'Nota actualizada');
    }

    public function destroy(Note $note): RedirectResponse
    {
        $note->delete();

        return redirect()->route('note.index')->with('status', 'Nota eliminada');
    }

    private function datos(Request $request): array
    {
        $data = $request->validate([
            'title'       => ['required', 'string', 'max:255'],
            'description' => ['required', 'string'],
            'date'        => ['required', 'date'],
            'done'        => ['sometimes', 'boolean'],
        ]);
        $data['done'] = $request->boolean('done');

        return $data;
    }
}
```

## Ejercicios

1. Añade a las notas un campo `priority` (1 a 3) con una migración nueva que use `after('date')`. Inclúyelo en `$fillable`, la validación, los formularios y las vistas.
2. Crea la ruta `/note/pending` que liste solo las notas con `done = false`. ¿Dónde tienes que definirla respecto a `/note/show/{note}`?
3. Restringe `{note}` a números con `whereNumber('note')` y comprueba qué responde `/note/show/abc`.
4. Sustituye las siete rutas por `Route::resource` y actualiza los nombres en las vistas.
5. Reto: mueve las reglas de validación a una clase con `php artisan make:request StoreNoteRequest` y úsala en `store` y `update`.
