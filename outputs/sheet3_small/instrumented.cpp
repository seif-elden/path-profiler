/* ---- added by instrument.py ---- */
#define PROF_NFUNC 5
#define PROF_NPATH 9
#define PROF_MAIN F_main
enum { F_main, F_square, F_cube, F_f1, F_f2 };
static const char *prof_func_name[] = {"main", "square", "cube", "f1", "f2"};
static const char *prof_path_name[] = {
    "main",   /* r = 0 */
    "main calls square",   /* r = 1 */
    "main calls cube",   /* r = 2 */
    "main calls f1",   /* r = 3 */
    "main calls f1 calls square",   /* r = 4 */
    "main calls f1 calls cube",   /* r = 5 */
    "main calls f2",   /* r = 6 */
    "main calls f2 calls square",   /* r = 7 */
    "main calls f2 calls cube",   /* r = 8 */
};
/* prof_inc[caller][callee] = what the call adds to r */
static const int prof_inc[PROF_NFUNC][PROF_NFUNC] = {
    {  0,   1,   2,   3,   6},   /* main */
    {  0,   0,   0,   0,   0},   /* square */
    {  0,   0,   0,   0,   0},   /* cube */
    {  0,   1,   2,   0,   0},   /* f1 */
    {  0,   1,   2,   0,   0},   /* f2 */
};
#include "prof.h"
/* ---- end of added part ---- */
// The program from sheet3.xlsx with the hand-written counters removed.
// The three loop limits come from the input file instead of being fixed.
#include <iostream>

using namespace std;

int square(int x);
int cube(int x);
int f1(int a, int b);
int f2(int a, int b);

int main()
{
    PROF_FUNCTION(F_main);
    int n1, n2, n3;
    cin >> n1 >> n2 >> n3;

    for (int i = 1; i <= n1; i++)
    {
        int s = square(i);
        cout << i << " " << s;
        int c = cube(i);
        cout << " " << c << endl;
    }
    for (int i = 1; i <= n2; i++)
    {
        int s = square(i);
        cout << i << " " << s << endl;
    }
    for (int j = 1; j <= n3; j++)
    {
        f1(j, j + 1);
        if (j > 6) f2(j, j + 1);
    }
    return 0;
}

int square(int x)
{
    PROF_FUNCTION(F_square);
    return x * x;
}

int cube(int x)
{
    PROF_FUNCTION(F_cube);
    return x * x * x;
}

int f1(int a, int b)
{
    PROF_FUNCTION(F_f1);
    for (int i = 1; i <= 5; i++)
    {
        int s1 = square(i);
        int c1 = cube(i);
        cout << s1 + c1;
    }
    return 0;
}

int f2(int a, int b)
{
    PROF_FUNCTION(F_f2);
    for (int i = 1; i <= 5; i++)
    {
        int s1 = square(i);
        int c1 = cube(i);
        int c2 = cube(i);
        cout << s1 + c1 + c2;
    }
    return 0;
}
