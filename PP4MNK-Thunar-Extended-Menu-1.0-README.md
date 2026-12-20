# PP4MNK Thunar Extended Menu 1.0

**By PP4MNK — 19 December 2026**  
For Trixie64_XFCE_FUSILLI / Puppy Linux with Thunar 4.20 and GTK 3.

## English

The package brings the ROX-inspired Puppy file/folder actions into Thunar's native
context menu. It does not patch Thunar, Fusilli, GTK, ROX or the panel, and does
not replace your existing custom actions. The installer merges 26 action definitions
into `~/.config/Thunar/uca.xml`; it skips its own Copy Path if a recognized
existing Copy Path action is found. Original entries and their IDs are retained.
The XML is reformatted, and a timestamped backup is made before changes. If no
user configuration exists, the system's default custom actions are retained.

### Installation
1. Click the PET in Puppy Package Manager / Thunar and accept installation.
2. Finish all ongoing file-copy/move operations. Close Thunar windows. If the
   action list has not refreshed, run `thunar -q` and launch Thunar again.
3. Right-click a folder, a regular file, audio file or multiple items. Actions
   depend on selection type and count; directory-only actions also may appear
   on an empty folder background, following Thunar's built-in UCA behavior.
4. Save your Puppy session if using a frugal live system with manual saves.

### Actions
| Action | Implementation |
|---|---|
| Add Bookmark | Shared GTK 3 bookmarks; folders only |
| Copy to… | Select destination; no overwrite, preserves attributes via GNU cp -a |
| Dir to New Window | Thunar --window |
| dir-to-iso | Existing ROX wrapper or xorriso/genisoimage/mkisofs |
| dir2pet | Existing ROX wrapper or Puppy dir2pet in terminal |
| dir2sfs | Existing ROX wrapper or mksquashfs (or dir2sfs) |
| dir2targz | Existing ROX wrapper or tar |
| Graphical Disk Map | Existing ROX wrapper, gdmap, baobab or size bars using du |
| ListDD | Existing ROX wrapper, ListDD, or readelf -d (safe static ELF inspection) |
| MultiRename | Existing ROX wrapper or native Thunar bulk renamer |
| Search with pFind | Existing ROX wrapper, pFind, Catfish or internal filename search |
| Trash (Puppy) | Confirmation, existing ROX Trash wrapper or GIO trash; no permanent deletion fallback |
| EasyTAG | Existing ROX wrapper or EasyTAG (must be installed) |
| pCompress | Existing ROX wrapper, pCompress or tar.gz |
| ROX File Manager | Open folder or file's parent in ROX |
| Customise Menu… | Manage the PP4MNK actions (not all Thunar actions) |
| Duplicate… | Safe copy beside the original |
| Link… | Absolute symbolic links to the selected items |
| Look Inside | Thunar for folders; installed archive viewer or read-only content inspection |
| Set Run Action… | GTK application chooser; set a MIME-type default |
| Set Icon… | Icon= for .desktop launchers; emblems for ordinary files/folders |
| Extended Attributes… | Read extended attributes; explicitly edit/remove user.* attributes |
| Count | Recursive count without following symlinks; report unreadable items |
| Set Type… | Inspect MIME and optionally write ROX's user.mime_type override |
| Permissions… | Edit POSIX rwx bits, nonrecursive |
| Copy Path | Clipboard (xclip preferred, GTK fallback); skip if existing recognized action |

Native Thunar actions (Copy, Cut, Paste, Rename, Delete, Properties, Find, Open
With and native Trash where available) are left intact and not cloned. Some
duplicates of native actions are intentionally offered with ROX-style names
to supply the requested workflow. Thunar itself controls native menu placement.
Individual actions are not placed in an added submenu.

### Compatibility / dependencies
Requires /usr/bin/python3, python3-gi, gir1.2-gtk-3.0, Thunar and its UCA plugin.
For the Puppy tools the package first checks familiar ROX SendTo/OpenWith
locations in XDG and ~/Choices for matching existing menu launchers (including
executable files, AppRun and suitable .desktop entries). No Puppy tool is
downloaded, bundled or reinstalled. Optional binaries are detected at action
time; missing tools produce an explanation or a fallback where possible.
No dependency is installed automatically. xclip or a clipboard manager is
recommended. GVfs metadata support is necessary for emblems. File operations
apply to local paths, not remote URI locations. Thunar may ignore the ROX
per-file MIME override; normal Thunar MIME associations still work. Thunar
does not offer arbitrary replacement icons for ordinary files/folders; its
native emblems are used instead. The direct pFind fallback opens pFind in the
selected directory's working directory; its own GUI may require selecting
the search directory. The precise Puppy launcher behavior depends on what is
installed on your machine.

### Manage, diagnose and uninstall
```sh
pp4mnk-thunar-menu --status
pp4mnk-thunar-menu --configure
pp4mnk-thunar-menu --install
pp4mnk-thunar-menu --remove
```
The Settings menu and context menu also provide a graphical configuration.
For other custom actions use Thunar's Edit > Configure custom actions.
An installer rerun enables all supplied actions again. To uninstall completely,
use Puppy Package Manager; the uninstall hook deletes only entries with the
PP4MNK action ID prefix. Existing and subsequently added actions are retained.
Backups are kept in the same folder as uca.xml. Do not overwrite any newer
customizations by restoring an old backup unless you need a full rollback.

## Español

Este PET incorpora al menú contextual de Thunar las funciones de ROX que
aparecen en la captura y reutiliza las aplicaciones propias de Puppy. Instálalo
haciendo clic en el archivo PET. No sustituye Thunar ni borra las acciones
personalizadas existentes. Las acciones de carpeta solo aparecen cuando
corresponde, y el resto se adapta a la selección. Copy Path preexistente se
conserva si coincide con uno de los nombres reconocidos.

Después de instalar, termina cualquier transferencia de archivos y cierra las
ventanas de Thunar. Si no aparecen las nuevas acciones, ejecuta `thunar -q`
y vuelve a abrir Thunar. Guarda la sesión de Puppy para conservar los cambios.

Puedes activar o desactivar las opciones individualmente desde
**Customise Menu…** o el lanzador **PP4MNK Thunar Extended Menu**. Las funciones
nativas (copiar, cortar, pegar, renombrar, eliminar, propiedades, buscar, abrir
con) siguen siendo las propias de Thunar; no se duplican artificialmente.

Los ejecutables de Puppy no se incluyen en el PET: se usan los lanzadores de
ROX ya instalados cuando se localizan. Si falta EasyTAG, dir2pet u otra utilidad
sin sustituto se muestra un error. Algunas herramientas tienen alternativa
(por ejemplo tar, mksquashfs, xorriso, readelf o búsqueda interna). Set Icon usa
emblemas en archivos y carpetas y permite cambiar Icon= en lanzadores .desktop.
Set Type modifica el atributo específico de ROX; Thunar puede ignorarlo.
La asociación de la aplicación se cambia con Set Run Action.
No se modifica el MIME global ni se instala ninguna dependencia automáticamente.

La desinstalación mediante PPM elimina solamente las entradas propias de este
PET (identificadas por ID). Mantiene las demás. Se generan copias de seguridad
de uca.xml antes de cada cambio real. Para modificar otras acciones, usa
Editar > Configurar acciones personalizadas de Thunar.

**Licencia:** GPL-3.0-or-later. Conserva el reconocimiento de autoría PP4MNK
y los avisos de licencia en las redistribuciones conforme a GPL. No se
reclama autoría de Thunar, ROX-Filer ni de las herramientas externas.
