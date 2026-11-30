# Laravel · Seeders, Factories y Fakers

[Descargar PDF](pdf/seeders.pdf)

## Para qué sirven

Hasta ahora hemos creado tablas con migraciones y datos a mano. En un proyecto real necesitamos dos cosas: **datos iniciales** (roles, categorías, un administrador) y **datos masivos de prueba** para desarrollar y probar.

| Herramienta | Para qué                                                       | Datos                  |
|-------------|----------------------------------------------------------------|------------------------|
| Seeder      | Inserta datos en la base de datos                              | Conocidos y repetibles |
| Factory     | Define cómo es un modelo «de mentira» y lo fabrica en cantidad | Aleatorios             |
| Faker       | Librería que genera textos, nombres o correos creíbles         | Aleatorios y realistas |

**Faker → Factory → Seeder → db:seed → Base de datos**

Antes de empezar, comprueba en el archivo `.env` que la conexión apunta a tu base de datos (aquí, `laravel`).

## Los seeders

Un seeder es una clase que «siembra» datos. Se crea con Artisan y queda en `database/seeders`, con el espacio de nombres `Database\Seeders`. Los datos se escriben en su método `run()`.

``` bash
php artisan make:seeder LibrosSeeder
```

Usamos el mismo ejemplo que en el tema de controladores: una tabla `libros` con los campos `titulo` y `autor`, y un modelo `Libro` con ambos en `$fillable`.

### Ejemplo: sembrar libros

Hay que importar el modelo con `use`:

``` php
namespace Database\Seeders;

use App\Models\Libro;
use Illuminate\Database\Seeder;

class LibrosSeeder extends Seeder
{
    public function run(): void
    {
        $libros = [
            ['titulo' => 'El juego de Ender',        'autor' => 'Orson Scott Card'],
            ['titulo' => 'La tabla de Flandes',      'autor' => 'Arturo Pérez-Reverte'],
            ['titulo' => 'La historia interminable', 'autor' => 'Michael Ende'],
            ['titulo' => 'El Señor de los Anillos',  'autor' => 'J.R.R. Tolkien'],
        ];

        foreach ($libros as $libro) {
            Libro::create($libro);
        }
    }
}
```

También se puede crear un único registro instanciando el modelo:

``` php
$libro = new Libro();
$libro->titulo = 'El libro del Seeder';
$libro->autor = 'Juan Seeder';
$libro->save();
```

### Datos iniciales que se pueden repetir

Un seeder de datos permanentes debe poder ejecutarse varias veces sin duplicar registros. Para eso se usa `updateOrCreate`, que funciona así:

- Busca al empleado por su `id` (en nuestra tabla, `emp_id`).
- Si existe, actualiza sus datos.
- Si no existe, lo crea.
- No genera duplicados al ejecutar varias veces el seeder.

Recibe dos arrays: el primero indica *cómo se busca* el registro y el segundo, *qué valores se guardan*.

``` php
namespace Database\Seeders;

use App\Models\Employee;
use Illuminate\Database\Seeder;

class EmployeesSeeder extends Seeder
{
    public function run(): void
    {
        $empleados = [
            ['emp_id' => 1, 'emp_firstname' => 'Ana',  'emp_lastname' => 'López',
             'emp_birth_date' => '1990-04-12', 'emp_hire_date' => '2015-09-01', 'salary' => 2400.50],
            ['emp_id' => 2, 'emp_firstname' => 'Luis', 'emp_lastname' => 'Martínez',
             'emp_birth_date' => '1985-11-30', 'emp_hire_date' => '2010-03-15', 'salary' => 3100.00],
        ];

        foreach ($empleados as $empleado) {
            Employee::updateOrCreate(
                ['emp_id' => $empleado['emp_id']],   // cómo se busca
                $empleado                            // valores a guardar
            );
        }

        $this->command->info('Empleados sembrados: ' . count($empleados));
    }
}
```

Ejecuta el seeder varias veces con `php artisan db:seed --class=EmployeesSeeder`: siempre habrá los mismos 2 registros, y si cambias un salario en el array, se actualizará en la base de datos.

Con `create()` y `updateOrCreate()` los campos deben estar en `$fillable` del modelo. Con `new` + `save()` no hace falta.

### Registrarlos en `DatabaseSeeder`

Un seeder recién creado todavía no se ejecuta con el comando general: hay que darlo de alta en `DatabaseSeeder`, en la misma carpeta.

``` php
class DatabaseSeeder extends Seeder
{
    public function run(): void
    {
        $this->call(LibrosSeeder::class);
    }
}
```

!!! warning "El orden importa cuando hay dependencias"
    Los seeders se ejecutan en el orden en que los llamas. Con un solo seeder no hay problema, pero si `libros` tuviera una clave foránea hacia otra tabla (por ejemplo `autores`), esa tabla debería sembrarse antes con `$this->call([AutoresSeeder::class, LibrosSeeder::class])`; si no, la base de datos rechaza el insert.

## Lanzar los seeders

| Comando                                    | Qué hace                                                    |
|--------------------------------------------|-------------------------------------------------------------|
| `php artisan db:seed`                      | Ejecuta `DatabaseSeeder` y todo lo que llama                |
| `php artisan db:seed --class=LibrosSeeder` | Ejecuta solo ese seeder                                     |
| `php artisan migrate --seed`               | Ejecuta las migraciones pendientes y luego los seeders      |
| `php artisan migrate:fresh --seed`         | Borra **todas** las tablas, las recrea y siembra desde cero |
| `php artisan migrate:refresh --seed`       | Deshace y rehace las migraciones, y siembra                 |

!!! danger "Cuidado con migrate:fresh"
    Elimina todos los datos. Úsalo en desarrollo, nunca en producción. En producción, Laravel pide confirmación y exige `--force` para ejecutar seeders.

!!! note "Si las tablas ya existen"
    `migrate --seed` solo crea las tablas que faltan. Para volver a empezar con la base limpia, usa `migrate:fresh --seed`.

## Los fakers

Datos como «Autor 1» o «Autor 2» no parecen reales, ni siquiera en pruebas. **Faker** (el paquete `fakerphp/faker`, que Laravel incluye en desarrollo) genera nombres, correos, frases o textos al azar con apariencia real.

En Laravel lo usas con el helper `fake()`. Dentro de una factory también existe `$this->faker`.

| Método                              | Genera                                                                     |
|-------------------------------------|----------------------------------------------------------------------------|
| `name()`                            | Nombre de persona. `name('male')` o `name('female')` lo limitan por género |
| `firstNameFemale()`, `lastName()`   | Nombre de pila femenino, apellido                                          |
| `sentence(6)`                       | Frase corta; el número indica las palabras                                 |
| `word()`                            | Una palabra                                                                |
| `text(200)`                         | Texto largo; el número es el máximo de caracteres                          |
| `phoneNumber()`                     | Teléfono                                                                   |
| `email()`, `safeEmail()`            | Correo (`safeEmail` usa dominios de ejemplo)                               |
| `numberBetween(1, 10)`              | Entero entre un mínimo y un máximo                                         |
| `randomNumber(3)`                   | Entero de hasta 3 cifras                                                   |
| `randomFloat(2, 5, 40)`             | Decimal con 2 decimales entre 5 y 40                                       |
| `randomElement([...])`              | Un elemento al azar de una lista                                           |
| `dateTimeBetween('-1 year')`        | Fecha y hora al azar en un rango                                           |
| `address()`, `city()`, `postcode()` | Dirección, ciudad, código postal                                           |

La lista completa está en la documentación de Faker. Algunos detalles útiles:

``` php
fake()->unique()->safeEmail();   // no repite valores en la misma ejecución (columnas unique)
fake()->optional()->address();    // a veces devuelve null (columnas nullable)
```

### Datos en español

Por defecto Faker genera datos en inglés. Para nombres, direcciones y teléfonos españoles, añade en `.env`:

``` ini
APP_FAKER_LOCALE=es_ES
```

### Faker dentro de un seeder

Se puede usar directamente en `run()`, aunque una factory es más limpia (siguiente sección):

``` php
public function run(): void
{
    $libro = new Libro();
    $libro->titulo = 'El libro de ' . fake()->firstNameFemale();
    $libro->autor = fake()->name();
    $libro->save();   // created_at y updated_at los rellena Eloquent
}
```

!!! tip "No rellenes las fechas a mano"
    Eloquent completa `created_at` y `updated_at` al guardar. Si algún día necesitas escribirlas, el formato es `Y-m-d H:i:s`: `i` son los minutos y `m` el mes.

## Las factories

Una factory describe **cómo es un modelo de prueba** y permite fabricar uno o muchos. Combina el modelo, Faker y, si hace falta, las relaciones.

``` bash
php artisan make:factory LibroFactory --model=Libro
```

Se crean en `database/factories`. El método `definition()` devuelve los valores de cada campo:

``` php
class LibroFactory extends Factory
{
    public function definition(): array
    {
        return [
            'titulo' => 'El libro de ' . fake()->firstNameFemale(),
            'autor'  => fake()->name(),
        ];
    }
}
```

Para que `Libro::factory()` exista, el modelo necesita el trait `HasFactory`:

``` php
use Illuminate\Database\Eloquent\Factories\HasFactory;

class Libro extends Model
{
    use HasFactory;
}
```

### Usar una factory

``` php
Libro::factory()->create();                          // 1 libro guardado en la BD
Libro::factory()->count(10)->create();               // 10 libros (también Libro::factory(10))
Libro::factory()->make();                            // se crea el objeto, sin guardarlo
Libro::factory()->create(['autor' => 'Michael Ende']); // fija un valor y el resto, aleatorio
```

Puedes probarlo sin escribir un seeder, en la consola interactiva: `php artisan tinker`.

### Estados

Un estado es una variante con nombre de la factory:

``` php
public function deTolkien(): static
{
    return $this->state(fn (array $atributos) => ['autor' => 'J.R.R. Tolkien']);
}

Libro::factory()->count(5)->deTolkien()->create();
```

### Llamar a las factories desde un seeder

Es el uso habitual: el seeder decide *cuántos* datos y la factory decide *cómo son*. Aquí se combinan los libros fijos con otros 30 aleatorios:

``` php
public function run(): void
{
    // libros conocidos
    Libro::create(['titulo' => 'El juego de Ender', 'autor' => 'Orson Scott Card']);

    // libros aleatorios
    Libro::factory()->count(30)->create();
}
```

Cuando los libros se relacionen con una tabla de autores, las factories permiten encadenar relaciones con `for()` y `has()`. Para lanzar el seeder desde cero:

``` bash
php artisan migrate:fresh --seed
```

!!! tip "La factory de User"
    Laravel trae `UserFactory` hecha. Si tu tabla tiene campos propios (`age`, `address`, `zip_code`), añádelos a su `definition()` y podrás hacer `User::factory()->count(20)->create()`.

## Fe de erratas

### Tema 7: Seeders, Factories y Fakers

| Dónde                 | Error                                                                                                                                 | Corrección                                                            |
|-----------------------|---------------------------------------------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------|
| Fakers (código final) | `$libro->created_at = date(...),` acaba en coma y la línea siguiente no lleva `;`: error de sintaxis                                  | Se eliminan: Eloquent rellena las fechas                              |
| Fakers (código final) | Formato `'Y-m-d H:m:s'`: `m` es el mes, no los minutos                                                                                | `Y-m-d H:i:s`                                                         |
| Fakers (código final) | `$libro->autor_id = 1` falla si no existe el autor 1                                                                                  | Un autor existente al azar, o una factory                             |
| Fakers (código final) | «Alfguara», «Palneta»; el literal `'Bromera'` partido en dos líneas                                                                   | «Alfaguara», «Planeta», «Bromera»                                     |
| Fakers (explicación)  | Se dice que Faker es una clase de Laravel y que va «en el factory», pero el ejemplo lo usa en un seeder y nunca explica las factories | Faker es un paquete aparte; se añade la sección de factories          |
| Cierre del tema       | `php artisan migrate --seed` «crea la tabla y la llena», pero no recrea tablas que ya existen                                         | `migrate:fresh --seed`                                                |
| Seeders               | Carpeta `database/seeds` (Laravel 7); nota sobre el orden cortada («aplicac»)                                                         | `database/seeders`; la nota se completa y se explica la clave foránea |
| Erratas               | «intruccion», «Fakers» con comillas mezcladas                                                                                         | Corregido                                                             |

### Tema 6: Controladores

| Dónde                                 | Error                                                                                             | Corrección                                             |
|---------------------------------------|---------------------------------------------------------------------------------------------------|--------------------------------------------------------|
| Introducción                          | `view(..., compact('products'), ]);`                                                              | Coma y corchete sobrantes fuera                        |
| Rutas de recursos                     | `/libros/crear`, `/libros/3/editar`, `//libros`, IP fija                                          | `/libros/create`, `/libros/3/edit`, `localhost`        |
| Rutas de `User`                       | Ruta `user.index` y `redirect` a `users.index`                                                    | Un solo nombre: `users.index`                          |
| `index()`                             | `all()` y `get()` comentados: `$usuarios` sin definir                                             | Una línea activa                                       |
| `create()` de prueba                  | Inserta con GET, falla en la 2.ª visita (email único) y ocupa el nombre del método del formulario | Seeder con `updateOrCreate` (sección «Los seeders»)    |
| Migración                             | `zipCode` como entero (pierde ceros)                                                              | `zip_code` string(5)                                   |
| `orWhere`, `Hash::make`, `response()` | Ejemplo sin `where` previo; algoritmo «en .env»; falta `return`                                   | Ejemplo encadenado; `config/hashing.php`; con `return` |

## Ejercicios

Trabajamos con la tabla `employees` y el modelo `Employee` de la práctica de controladores. Recuerda que `emp_id` no es autoincremental: hay que darle un valor al crear cada empleado.

1.  Crea `EmployeesSeeder` con 5 empleados fijos (con `emp_id`, nombre, apellidos, fechas de nacimiento y contratación, y `salary`), regístralo en `DatabaseSeeder` y ejecuta `php artisan migrate:fresh --seed`.
2.  Lanza `php artisan db:seed --class=EmployeesSeeder` dos veces. ¿Qué error aparece y por qué? Cambia `create` por `updateOrCreate` usando `emp_id` como campo de búsqueda y repite la prueba.
3.  Crea `EmployeeFactory` con `emp_firstname`, `emp_lastname`, `emp_birth_date`, `emp_hire_date` y `salary`. Para `emp_id` usa `fake()->unique()->numberBetween(1000, 9999)`. Genera 5 empleados con `tinker` y comprueba el resultado en la tabla.
4.  Haz que la fecha de contratación sea siempre posterior a los 18 años del empleado, y que `salary` esté entre 1.200 y 4.500 con 2 decimales.
5.  Pon `APP_FAKER_LOCALE=es_ES` y compara los nombres y apellidos que genera Faker antes y después.
6.  Añade a `EmployeeFactory` un estado `directivo` con un salario superior a 4.000 y crea 3 empleados con él.
7.  Reto: haz que `EmployeesSeeder` cree los 5 empleados fijos más 100 aleatorios, y comprueba el resultado con los listados ordenados y filtrados de la práctica de controladores.
