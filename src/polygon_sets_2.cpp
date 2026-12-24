#include "polygon_sets_2.h"

std::vector<compas::Rings>
pmp_polygon_union(const std::vector<compas::Rings>& polygons)
{
    return compas::rings_from_polygon_set(compas::polygon_set_from_rings(polygons));
}

std::vector<compas::Rings>
pmp_polygon_intersection(const std::vector<compas::Rings>& a, const std::vector<compas::Rings>& b)
{
    compas::ExactPolygonSet_2 set = compas::polygon_set_from_rings(a);
    set.intersection(compas::polygon_set_from_rings(b));
    return compas::rings_from_polygon_set(set);
}

std::vector<compas::Rings>
pmp_polygon_difference(const std::vector<compas::Rings>& a, const std::vector<compas::Rings>& b)
{
    compas::ExactPolygonSet_2 set = compas::polygon_set_from_rings(a);
    set.difference(compas::polygon_set_from_rings(b));
    return compas::rings_from_polygon_set(set);
}


NB_MODULE(_polygon_sets_2, m) {
    m.def(
        "polygon_union",
        &pmp_polygon_union,
        "Union of polygons with holes.\n\n"
        "Parameters\n"
        "----------\n"
        "polygons : list\n"
        "    List of polygons, each a list of Nx2 matrices (float64): the boundary, then the holes\n"
        "\n"
        "Returns\n"
        "-------\n"
        "list\n"
        "    List of disjoint polygons in the same form",
        "polygons"_a);

    m.def(
        "polygon_intersection",
        &pmp_polygon_intersection,
        "Intersection of two sets of polygons with holes.\n\n"
        "Parameters\n"
        "----------\n"
        "a : list\n"
        "    List of polygons, each a list of Nx2 matrices (float64): the boundary, then the holes\n"
        "b : list\n"
        "    The second set, in the same form\n"
        "\n"
        "Returns\n"
        "-------\n"
        "list\n"
        "    List of disjoint polygons in the same form",
        "a"_a,
        "b"_a);

    m.def(
        "polygon_difference",
        &pmp_polygon_difference,
        "Difference of two sets of polygons with holes.\n\n"
        "Parameters\n"
        "----------\n"
        "a : list\n"
        "    List of polygons, each a list of Nx2 matrices (float64): the boundary, then the holes\n"
        "b : list\n"
        "    The set taken from the first, in the same form\n"
        "\n"
        "Returns\n"
        "-------\n"
        "list\n"
        "    List of disjoint polygons in the same form",
        "a"_a,
        "b"_a);
}
