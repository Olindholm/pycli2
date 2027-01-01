# `run` prints the result and exits

`run` is a complete CLI program. It prints what the selected function returns to stdout, as
`str(...)`, and exits with status 0. Nothing is printed for `None`. An existing function can then be
used from the CLI as it is, without a wrapper that prints its result.

`run` never returns, and is typed as such. The exit status only tells whether the function completed,
so it is 0 whatever the function returned. If the function raises, the exception propagates unchanged
and no result is printed. A function sets another exit status with `sys.exit`.

The CLI user can ask for JSON instead, with `--outs json`. Another program then reads the result, which
makes two exceptions: `None` is printed as `null`, so that there always is a JSON document, and the exit
status is 1 if the function completed but its result could not be encoded, so that the program notices.

## Considered Options

- **Return the value**, as `run` did before. The result is then not shown unless every program prints
  it, and it invites `sys.exit(run(main))`, which silently uses the result as the exit status.
- **Use the value as the exit status.** A function that returns a number, such as a sum, would then
  look like it failed. The result would also not be shown.
- **Print only when asked**, by the developer or the CLI user. Showing the result is what nearly
  everyone wants, so it would be one more thing to know about, and to add to every program.

## Consequences

- Code after `run` never executes.
- Functions with an incidental return value print it. To avoid that, they must return `None`, or be
  wrapped in a function that does.
