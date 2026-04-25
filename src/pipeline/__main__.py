import click
from pipeline.cli.import_cmd import import_cmd
from pipeline.cli.extract_cmd import extract_cmd
from pipeline.cli.analyze_cmd import analyze_cmd
from pipeline.cli.score_cmd import score_cmd
from pipeline.cli.review_cmd import review_cmd
from pipeline.cli.format_cmd import format_cmd
from pipeline.cli.package_cmd import package_cmd
from pipeline.cli.status_cmd import status_cmd, venues_cmd


@click.group()
def cli():
    """Paper publishing pipeline — analyze, score, format, and package papers for submission."""


cli.add_command(import_cmd, name="import")
cli.add_command(extract_cmd, name="extract")
cli.add_command(analyze_cmd, name="analyze")
cli.add_command(score_cmd, name="score")
cli.add_command(review_cmd, name="review")
cli.add_command(format_cmd, name="format")
cli.add_command(package_cmd, name="package")
cli.add_command(status_cmd, name="status")
cli.add_command(venues_cmd, name="venues")

if __name__ == "__main__":
    cli()
