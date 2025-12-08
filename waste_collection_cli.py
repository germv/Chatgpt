from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path
from waste_collection.service import WasteCollectionService

DEFAULT_DB_PATH = Path.home() / ".waste_collection" / "data.json"
DATE_FORMAT = "%Y-%m-%d %H:%M"


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Beheer inzamelpunten en afvalophalingen voor je gemeente of bedrijf.",
        formatter_class=argparse.RawTextHelpFormatter,
    )
    parser.add_argument(
        "--database",
        type=Path,
        default=DEFAULT_DB_PATH,
        help=(
            "Pad naar het JSON-bestand waar de gegevens worden opgeslagen. "
            "Standaard: ~/.waste_collection/data.json"
        ),
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    add_stream = subparsers.add_parser("add-stream", help="Voeg een nieuwe afvalstroom toe")
    add_stream.add_argument("name", help="Naam van de afvalstroom, bijv. 'PMD'")
    add_stream.add_argument("description", help="Korte omschrijving")
    add_stream.add_argument("frequency", help="Ophaalfrequentie, bijv. 'Elke dinsdag'")

    list_streams = subparsers.add_parser("list-streams", help="Toon alle geregistreerde afvalstromen")

    add_point = subparsers.add_parser("add-point", help="Voeg een inzamelpunt toe")
    add_point.add_argument("identifier", help="Unieke naam of code voor het inzamelpunt")
    add_point.add_argument("address", help="Straat en huisnummer")
    add_point.add_argument("city", help="Gemeente")
    add_point.add_argument("postal_code", help="Postcode")
    add_point.add_argument("--notes", help="Extra opmerkingen", default=None)

    list_points = subparsers.add_parser("list-points", help="Toon alle inzamelpunten")

    schedule = subparsers.add_parser("schedule", help="Plan een nieuwe ophaling")
    schedule.add_argument("point_id", help="Identifier van het inzamelpunt")
    schedule.add_argument("waste_stream", help="Naam van de afvalstroom")
    schedule.add_argument(
        "collection_time",
        help=f"Datum en tijd van ophaling in formaat {DATE_FORMAT}",
    )
    schedule.add_argument("--notes", help="Optionele opmerking", default=None)

    list_sched = subparsers.add_parser("list-schedules", help="Toon geplande ophalingen")
    list_sched.add_argument("--point", help="Filter op inzamelpunt", default=None)

    upcoming = subparsers.add_parser("upcoming", help="Toon komende ophalingen")
    upcoming.add_argument("--point", help="Filter op inzamelpunt", default=None)
    upcoming.add_argument("--waste-stream", help="Filter op afvalstroom", default=None)
    upcoming.add_argument(
        "--within-days",
        type=int,
        default=30,
        help="Aantal dagen vooruit om te kijken (standaard 30)",
    )

    return parser


def _print_streams(service: WasteCollectionService) -> None:
    streams = service.list_waste_streams()
    if not streams:
        print("Geen afvalstromen geregistreerd.")
        return
    for stream in streams:
        print(f"- {stream.name}: {stream.description} (frequentie: {stream.collection_frequency})")


def _print_points(service: WasteCollectionService) -> None:
    points = service.list_collection_points()
    if not points:
        print("Geen inzamelpunten geregistreerd.")
        return
    for point in points:
        notes = f" - {point.notes}" if point.notes else ""
        print(f"- {point.identifier}: {point.address}, {point.postal_code} {point.city}{notes}")


def _print_schedules(service: WasteCollectionService, *, point: str | None = None) -> None:
    schedules = service.list_schedules(point_id=point)
    if not schedules:
        print("Geen ophalingen gepland.")
        return
    for schedule in schedules:
        time_str = schedule.collection_time.strftime(DATE_FORMAT)
        notes = f" ({schedule.notes})" if schedule.notes else ""
        print(f"- {time_str} | {schedule.point_id} | {schedule.waste_stream}{notes}")


def _print_upcoming(service: WasteCollectionService, *, point: str | None, waste_stream: str | None, within_days: int) -> None:
    schedules = service.upcoming_collections(point_id=point, waste_stream=waste_stream, within_days=within_days)
    if not schedules:
        print("Geen ophalingen gevonden binnen de gevraagde periode.")
        return
    for schedule in schedules:
        time_str = schedule.collection_time.strftime(DATE_FORMAT)
        notes = f" ({schedule.notes})" if schedule.notes else ""
        print(f"- {time_str} | {schedule.point_id} | {schedule.waste_stream}{notes}")


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    service = WasteCollectionService(args.database)

    try:
        if args.command == "add-stream":
            service.add_waste_stream(args.name, args.description, args.frequency)
            print(f"Afvalstroom '{args.name}' toegevoegd.")
        elif args.command == "list-streams":
            _print_streams(service)
        elif args.command == "add-point":
            service.add_collection_point(args.identifier, args.address, args.city, args.postal_code, notes=args.notes)
            print(f"Inzamelpunt '{args.identifier}' toegevoegd.")
        elif args.command == "list-points":
            _print_points(service)
        elif args.command == "schedule":
            collection_time = datetime.strptime(args.collection_time, DATE_FORMAT)
            service.schedule_collection(args.point_id, args.waste_stream, collection_time, notes=args.notes)
            print("Ophaling ingepland.")
        elif args.command == "list-schedules":
            _print_schedules(service, point=args.point)
        elif args.command == "upcoming":
            _print_upcoming(service, point=args.point, waste_stream=args.waste_stream, within_days=args.within_days)
    except ValueError as exc:
        parser.error(str(exc))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
