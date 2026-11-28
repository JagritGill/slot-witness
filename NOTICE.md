# Attribution and dependencies

Original project code, tests, synthetic fixtures and documentation were written
with AI assistance for this portfolio project. They are MIT licensed; no claim
of exclusive invention of matching, Hall witnesses or residual flow is made.
No third-party implementation, fixture or documentation text is vendored.
[Research notes](docs/related-work.md) credit comparable tools and inspiration.

Runtime and tests use Python's standard library. Python is separately licensed
under the [PSF license and notices](https://docs.python.org/3/license.html); it is
not bundled or relicensed here. There are no pip or npm dependencies to install.

CI references [actions/checkout](https://github.com/actions/checkout) at
`3d3c42e5aac5ba805825da76410c181273ba90b1` and
[actions/setup-python](https://github.com/actions/setup-python) at
`ece7cb06caefa5fff74198d8649806c4678c61a1`. Both upstream projects are MIT licensed;
their code is fetched by CI, not included in this repository. Pins and license
references follow the previously verified portfolio workflow. Routine release
inventory, example-check and preservation conventions follow that workflow too;
the assignment implementation and fixtures were written for this project.

Local checks do not imply remote CI success. Verification should cite the exact
published commit and observed run. No adoption or performance claims are made.
