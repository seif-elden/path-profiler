/* ---- added by instrument.py ---- */
#define PROF_NFUNC 5
#define PROF_NPATH 8
#define PROF_MAIN F_main
enum { F_cube, F_square, F_f1, F_f2, F_main };
static const char *prof_func_name[] = {"cube", "square", "f1", "f2", "main"};
static const char *prof_path_name[] = {
    "main",   /* r = 0 */
    "main calls f1",   /* r = 1 */
    "main calls f1 calls cube",   /* r = 2 */
    "main calls f2",   /* r = 3 */
    "main calls f2 calls square",   /* r = 4 */
    "main calls f2 calls cube",   /* r = 5 */
    "main calls cube",   /* r = 6 */
    "main calls square",   /* r = 7 */
};
/* prof_inc[caller][callee] = what the call adds to r */
static const int prof_inc[PROF_NFUNC][PROF_NFUNC] = {
    {  0,   0,   0,   0,   0},   /* cube */
    {  0,   0,   0,   0,   0},   /* square */
    {  1,   0,   0,   0,   0},   /* f1 */
    {  2,   1,   0,   0,   0},   /* f2 */
    {  6,   7,   1,   3,   0},   /* main */
};
#include "prof.h"
/* ---- end of added part ---- */
/* The timed example from the lecture (slides 29-34). It takes about 8 seconds. */
#include <stdio.h>
#include <unistd.h>

int cube(int x)
{
    PROF_FUNCTION(F_cube);
    sleep(2);               /* simulate longer computation */
    return x * x * x;
}

int square(int x)
{
    PROF_FUNCTION(F_square);
    sleep(1);               /* simulate shorter computation */
    return x * x;
}

void f1(void)
{
    PROF_FUNCTION(F_f1);
    cube(2);
}

void f2(void)
{
    PROF_FUNCTION(F_f2);
    square(2);
    cube(4);
}

int main(void)
{
    PROF_FUNCTION(F_main);
    f1();
    f2();
    cube(3);
    square(4);
    return 0;
}
