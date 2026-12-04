# BookFetch

[BookFetch](https://github.com/NyxorLabs/BookFetch) is a self-hosted application for organizing authorized book downloads
and exporting EPUB, CBZ and audio files.

## Initial Setup

Open the BookFetch container shell and run the following command to obtain the one-time setup code:

```sh
python -m server.admin setup-code
```

Open the Web UI to create the administrator account. Select EN or RU to change the interface language.
For existing Host Paths, ensure the configured user and group have write access before starting the application.

See the [user guide](https://github.com/NyxorLabs/BookFetch/blob/main/docs/user-guide.en.md) for provider configuration,
storage and export.
