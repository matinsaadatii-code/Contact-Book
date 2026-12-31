from rich.console import Console
from rich.markup import escape
from rich.panel import Panel
from rich.table import Table

console = Console()


def _value(value) -> str:
    """متن کاربر را escape می‌کند تا به عنوان دستور رنگ خوانده نشود."""
    return escape(str(value)) if value else '-'


def success(message):
    console.print(escape(str(message)), style='green')


def error(message):
    console.print(escape(str(message)), style='bold red')


def warning(message):
    console.print(escape(str(message)), style='yellow')


def show_menu(options: list[str], username: str | None = None):
    lines = '\n'.join(f'[cyan]{i:>2}.[/cyan] {option}' for i, option in enumerate(options, start=1))
    title = '📇 Contact Book'

    if username:
        title += f' ({escape(username)})'

    console.print()
    console.print(Panel(lines, title=title, subtitle='/q = back', expand=False, border_style='blue'))


def show_contacts(contacts):
    table = Table(title=f'Contacts ({len(contacts)})', header_style='bold cyan', show_lines=True)
    table.add_column('ID', justify='right')

    for column in ('Name', 'Phone', 'Email', 'Address', 'Note'):
        table.add_column(column, overflow='fold')

    for c in contacts:
        table.add_row(str(c.id), _value(c.name), _value(c.phone), _value(c.email), _value(c.address), _value(c.note))

    console.print(table)


def show_contact(title: str, contact):
    fields = (('ID', contact.id), ('Name', contact.name), ('Phone', contact.phone),
              ('Email', contact.email), ('Address', contact.address), ('Note', contact.note))
    body = '\n'.join(f'[bold]{label:<8}[/bold] {_value(value)}' for label, value in fields)

    console.print(Panel(body, title=title, expand=False, border_style='green'))


def show_validation_error(e):
    error('Validation Error:')

    for item in e.errors():
        field = item['loc'][0] if item['loc'] else 'input'
        error(f"  - {field}: {item['msg']}")