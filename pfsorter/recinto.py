"""Linux portable · backend selected at build time, never from user input.

The Flatpak package has a different, mandatory Landlock implementation.
The portable build exclusively uses the namespaces and read-only mounts.
"""
FLATPAK=False
