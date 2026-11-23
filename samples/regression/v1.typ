#set page(width: 25.4cm, height: 14.29cm, margin: (x: 1.6cm, top: 1.4cm, bottom: 1.8cm), footer: context {
  set text(size: 11pt, fill: gray)
  align(left)[Applied Regression Analysis -- Bocconi University]
})
#set text(font: "Libertinus Serif", size: 20pt)
#set par(leading: 0.7em)
#show heading.where(level: 1): set text(size: 30pt, fill: rgb("#0b3d91"))
#show heading.where(level: 1): set block(below: 0.9em)
#set list(spacing: 0.9em)

#let pts = ((0.08, 0.20), (0.18, 0.30), (0.27, 0.28), (0.38, 0.47), (0.47, 0.52), (0.58, 0.58), (0.68, 0.71), (0.79, 0.66), (0.90, 0.85))
#let fy(l0, l1, x) = l0.at(1) + (l1.at(1) - l0.at(1)) * (x - l0.at(0)) / (l1.at(0) - l0.at(0))
#let plot(points, l0, l1, col: red, resid: false, w: 11cm, h: 6.2cm) = box(width: w, height: h, stroke: 0.6pt + gray, {
  if resid {
    for p in points {
      place(top + left, line(start: (p.at(0) * w, (1 - p.at(1)) * h), end: (p.at(0) * w, (1 - fy(l0, l1, p.at(0))) * h), stroke: 0.8pt + luma(120)))
    }
  }
  for p in points {
    place(top + left, dx: p.at(0) * w - 3pt, dy: (1 - p.at(1)) * h - 3pt, circle(radius: 3pt, fill: rgb("#0b3d91"), stroke: none))
  }
  place(top + left, line(start: (l0.at(0) * w, (1 - l0.at(1)) * h), end: (l1.at(0) * w, (1 - l1.at(1)) * h), stroke: 1.8pt + col))
})
#v(3cm)
= Applied Regression Analysis
#text(size: 24pt)[Lecture 2: Linear regression]
#v(1fr)
Prof. M. Ferrari

#pagebreak()
= Outline
- The linear model
- Least squares and residuals
- Interpretation and fit
- Assumptions and diagnostics
- Multiple regression

#pagebreak()
= What is regression?
- Explain a response $y$ using one or more predictors $x$.
- We model the average of $y$ for a given $x$.
- Goal: description, prediction, or both.

#pagebreak()
= The simple linear model
$ y_i = beta_0 + beta_1 x_i + epsilon_i, quad epsilon_i tilde N(0, sigma^2) $
- $beta_0$ intercept, $beta_1$ slope.
- $epsilon_i$ is the part we cannot explain.

#pagebreak()
= Data and fitted line
#align(center)[#plot(pts, (0, 0.17), (1, 0.82))]
The line summarises the trend in the cloud of points.

#pagebreak()
= Least squares
Choose $hat(beta)_0, hat(beta)_1$ to minimise
$ sum_(i=1)^n (y_i - beta_0 - beta_1 x_i)^2 $
$ hat(beta)_1 = (sum (x_i - overline(x))(y_i - overline(y))) / (sum (x_i - overline(x))^2), quad hat(beta)_0 = overline(y) - hat(beta)_1 overline(x) $

#pagebreak()
= Residuals
#align(center)[#plot(pts, (0, 0.15), (1, 0.84), resid: true, col: rgb("#7a1f1f"))]
Residual $e_i = y_i - hat(y)_i$: the vertical gap to the line.

#pagebreak()
= Interpreting the coefficients
- $hat(beta)_1$: expected change in $y$ for one more unit of $x$.
- $hat(beta)_0$: expected $y$ at $x = 0$, often not meaningful.
- Association, not necessarily causation.

#pagebreak()
= Goodness of fit: R-squared
$ R^2 = 1 - (sum e_i^2) / (sum (y_i - overline(y))^2) $
- Share of the variance of $y$ explained by the model.
- Between 0 and 1.

#pagebreak()
= Example: house prices
- Response: price in thousands of euro.
- Predictor: floor area in square metres.
- Fitted model: $hat("price") = 42 + 3.1 dot "area"$.
- Ten more square metres add about 31 thousand euro.

#pagebreak()
= Example: house prices
- Response: price in thousands of euro.
- Predictor: floor area in square metres.
- Fitted model: $hat("price") = 42 + 3.1 dot "area"$.
- Ten more square metres add about 31 thousand euro.

#pagebreak()
= Multiple regression
$ y_i = beta_0 + beta_1 x_(i 1) + dots + beta_p x_(i p) + epsilon_i $
- Each coefficient is the effect holding the others fixed.
- In matrix form $hat(bold(beta)) = (X^T X)^(-1) X^T bold(y)$.

#pagebreak()
= Assumptions
- Linearity of the mean.
- Independent errors.
- Constant variance.
- Normal errors (needed for small-sample inference only).

#pagebreak()
= Checking assumptions: residual plot
#align(center)[#plot(((0.1, 0.55), (0.2, 0.45), (0.3, 0.6), (0.4, 0.42), (0.5, 0.58), (0.6, 0.47), (0.7, 0.62), (0.8, 0.4), (0.9, 0.55)), (0, 0.5), (1, 0.5), col: gray)]
No pattern around zero is what we want to see.

#pagebreak()
= Outliers and leverage
#align(center)[#plot(pts + ((0.92, 0.95),), (0, 0.17), (1, 0.90), col: rgb("#7a1f1f"))]
- Points far from the others can pull the line.
- Check them before deciding what to do.

#pagebreak()
= Multicollinearity
- Predictors that are strongly correlated make coefficients unstable.
- Variance inflation factor: $"VIF"_j = 1 / (1 - R_j^2)$.
- Values above 10 are a warning sign.

#pagebreak()
= Model selection
- Adjusted $R^2$ penalises extra predictors.
- AIC and BIC trade fit against complexity.
- Validate on data not used for fitting.

#pagebreak()
= Summary
- Least squares fits a line through the cloud.
- Residuals tell us whether the model is adequate.
- $R^2$ measures fit, not truth.

#pagebreak()
= Exercises
- Sheet 2, problems 1 to 6.
- Bring your laptop to the lab session.

#pagebreak()
= References
- Chapters 3 and 4 of the course textbook.
- Lecture notes, week 2.
