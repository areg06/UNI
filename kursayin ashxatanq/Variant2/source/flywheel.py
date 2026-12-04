"""Exact support lines of the coursework's parametric energy–mass interpolation.

The canonical data and rounded scales are supplied by calc.py.  Both coordinates
use the SAME position parameter j and the original PCHIP derivatives, so this is
the graphical elimination of phi, not a new fit treating energy as a function of
inertia.  j=0 and j=8 coincide; the original one-sided endpoint derivatives are
retained.  Consequently the hand-interpolated loop is closed and piecewise C1,
without imposing an unprovided smoothness condition across the periodic seam.

The tangent-angle convention is the formula printed on the supplied manual's
page 46 (without adding a factor 1/2).  Its flywheel-inertia formula is page 47.
"""
import math


def polynomial(coeff, u):
    a, b, c, d = coeff
    return ((a*u+b)*u+c)*u+d


def _stationary(coeff):
    """All real stationary parameters of a cubic within its closed unit interval."""
    a, b, c = 3*coeff[0], 2*coeff[1], coeff[2]
    if abs(a) < 1e-12:
        roots = [] if abs(b) < 1e-12 else [-c/b]
    else:
        discriminant = b*b-4*a*c
        if discriminant < -1e-10:
            roots = []
        else:
            q = -0.5*(b+math.copysign(math.sqrt(max(0.0, discriminant)), b))
            roots = [-b/(2*a)] if abs(q) < 1e-14 else [q/a, c/q]
    return [min(1.0, max(0.0, u)) for u in roots if -1e-10 <= u <= 1+1e-10]


def _hermite(v0, v1, m0, m1):
    return (2*v0-2*v1+m0+m1, -3*v0+3*v1-2*m0-m1, m0, v0)


def evaluate(result, j):
    """Return local signed drawing coordinates (I ordinate mm, energy ordinate mm)."""
    j = min(8.0, max(0.0, float(j)))
    if abs(j-round(j)) < 1e-12:
        row = result['rows'][round(j)]
        return row['Imm'], row['DEmm']
    k = min(7, int(j))
    segment = result['segments'][k]
    return polynomial(segment['x'], j-k), polynomial(segment['y'], j-k)


def sample(result, count=801):
    return [evaluate(result, 8*k/(count-1)) for k in range(count)]


def _support(result, slope, upper):
    candidates = []
    for k, segment in enumerate(result['segments']):
        difference = tuple(y-slope*x for x, y in zip(segment['x'], segment['y']))
        for u in [0.0, 1.0, *_stationary(difference)]:
            x = polynomial(segment['x'], u)
            y = polynomial(segment['y'], u)
            candidates.append((y-slope*x, k+u, x, y))
    intercept, j, x, y = (max if upper else min)(candidates, key=lambda p: p[0])
    return dict(slope=slope, intercept_mm=intercept, contact_j=j,
                contact_x_mm=x, contact_y_mm=y,
                contact_I=x*result['mu_i'], contact_DEjoule=y*result['mu_t'])


def build(rows, mu_i, mu_t, omega, delta, slopes):
    """Build exact cubic segments, global supports and the prescribed inertia result.

    rows: nine dicts with j, I, Imm, DEmm and DEjoule.  slopes is the canonical
    model._pchip_slopes function; no second interpolation convention is introduced.
    All roots of y'(j)-slope*x'(j) are considered, together with every knot/end.
    Thus intercept extrema are global over the full cubic curve, not a grid search
    and not merely maxima/minima of the nine plotted vertices.
    """
    if len(rows) != 9 or not 0 < delta < 1:
        raise ValueError('Expected positions 0..8 and 0 < delta < 1')
    js = [row['j'] for row in rows]
    xs = [row['Imm'] for row in rows]
    ys = [row['DEmm'] for row in rows]
    if js != list(range(9)) or abs(xs[0]-xs[-1])+abs(ys[0]-ys[-1]) > 1e-9:
        raise ValueError('The position-ordered loop must close at j=8')
    mx, my = slopes(js, xs), slopes(js, ys)
    segments = []
    for k in range(8):
        segments.append(dict(j0=k, x=_hermite(xs[k], xs[k+1], mx[k], mx[k+1]),
                             y=_hermite(ys[k], ys[k+1], my[k], my[k+1]),
                             bezier=((xs[k], ys[k]),
                                     (xs[k]+mx[k]/3, ys[k]+my[k]/3),
                                     (xs[k+1]-mx[k+1]/3, ys[k+1]-my[k+1]/3),
                                     (xs[k+1], ys[k+1]))))
    base = mu_i/mu_t*omega**2
    result = dict(rows=rows, segments=segments, slopes_i=mx, slopes_e=my,
                  mu_i=mu_i, mu_t=mu_t, omega=omega, delta=delta,
                  tan_psi_max=base*(1+delta), tan_psi_min=base*(1-delta))
    result['psi_max_deg'] = math.degrees(math.atan(result['tan_psi_max']))
    result['psi_min_deg'] = math.degrees(math.atan(result['tan_psi_min']))
    result['upper'] = _support(result, result['tan_psi_max'], True)
    result['lower'] = _support(result, result['tan_psi_min'], False)
    result['a_mm'] = result['upper']['intercept_mm']
    result['b_mm'] = result['lower']['intercept_mm']
    result['ab_mm'] = result['a_mm']-result['b_mm']
    result['inertia'] = result['ab_mm']*mu_t/(delta*omega**2)
    return result


def validate(result, tolerance=1e-8):
    """Validate closure, exact global envelopes, contacts and the inertia identity.

    Envelope extrema are checked at every cubic endpoint and stationary point,
    rather than relying on a finite collection of plotted vertices.
    """
    closure = math.dist(evaluate(result, 0), evaluate(result, 8))
    if closure > tolerance:
        raise ValueError('The energy–mass cycle is not closed')
    report = dict(closure_error_mm=closure)
    for key, sign in [('upper', 1), ('lower', -1)]:
        support = result[key]
        slope, intercept = support['slope'], support['intercept_mm']
        gaps = []
        for segment in result['segments']:
            difference = tuple(y-slope*x for x, y in zip(segment['x'], segment['y']))
            for u in [0.0, 1.0, *_stationary(difference)]:
                gaps.append(sign*(intercept-polynomial(difference, u)))
        minimum = min(gaps)
        x, y = evaluate(result, support['contact_j'])
        residual = y-slope*x-intercept
        if minimum < -tolerance or abs(residual) > tolerance:
            raise ValueError(f'{key} line fails its global envelope/contact check')
        report[key+'_min_gap_mm'] = minimum
        report[key+'_contact_residual_mm'] = residual
    expected = result['ab_mm']*result['mu_t']/(result['delta']*result['omega']**2)
    residual = result['inertia']-expected
    if not result['ab_mm'] > 0 or not result['inertia'] > 0 or abs(residual) > tolerance:
        raise ValueError('Invalid flywheel inertia or intercept distance')
    report['inertia_residual'] = residual
    return report
