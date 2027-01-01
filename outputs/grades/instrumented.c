/* ---- added by instrument.py ---- */
#define PROF_NFUNC 8
#define PROF_NPATH 10
#define PROF_MAIN F_main
enum { F_average, F_letter, F_swap, F_read_students, F_sort_students, F_print_students, F_print_summary, F_main };
static const char *prof_func_name[] = {"average", "letter", "swap", "read_students", "sort_students", "print_students", "print_summary", "main"};
static const char *prof_path_name[] = {
    "main",   /* r = 0 */
    "main calls read_students",   /* r = 1 */
    "main calls read_students calls average",   /* r = 2 */
    "main calls sort_students",   /* r = 3 */
    "main calls sort_students calls swap",   /* r = 4 */
    "main calls print_students",   /* r = 5 */
    "main calls print_students calls letter",   /* r = 6 */
    "main calls print_summary",   /* r = 7 */
    "main calls print_summary calls letter",   /* r = 8 */
    "main calls print_summary calls average",   /* r = 9 */
};
/* prof_inc[caller][callee] = what the call adds to r */
static const int prof_inc[PROF_NFUNC][PROF_NFUNC] = {
    {  0,   0,   0,   0,   0,   0,   0,   0},   /* average */
    {  0,   0,   0,   0,   0,   0,   0,   0},   /* letter */
    {  0,   0,   0,   0,   0,   0,   0,   0},   /* swap */
    {  1,   0,   0,   0,   0,   0,   0,   0},   /* read_students */
    {  0,   0,   1,   0,   0,   0,   0,   0},   /* sort_students */
    {  0,   1,   0,   0,   0,   0,   0,   0},   /* print_students */
    {  2,   1,   0,   0,   0,   0,   0,   0},   /* print_summary */
    {  0,   0,   0,   1,   3,   5,   7,   0},   /* main */
};
#include "prof.h"
/* ---- end of added part ---- */
/* Reads students and their marks, sorts them and prints a small report.
 * Input: the number of students, then one line each: id mark1 mark2 mark3 mark4
 */
#include <stdio.h>
#include <stdlib.h>

#define MARKS 4
#define MAX_STUDENTS 100000

struct student {
    int id;
    int marks[MARKS];
    double average;
};

struct student students[MAX_STUDENTS];

double average(const int *values, int n)
{
    PROF_FUNCTION(F_average);
    int i, sum = 0;
    for (i = 0; i < n; i++)
        sum += values[i];
    return (double)sum / n;
}

char letter(double mark)
{
    PROF_FUNCTION(F_letter);
    if (mark >= 85) return 'A';
    if (mark >= 75) return 'B';
    if (mark >= 65) return 'C';
    if (mark >= 50) return 'D';
    return 'F';
}

void swap(struct student *a, struct student *b)
{
    PROF_FUNCTION(F_swap);
    struct student t = *a;
    *a = *b;
    *b = t;
}

int read_students(void)
{
    PROF_FUNCTION(F_read_students);
    int n, i, j;
    if (scanf("%d", &n) != 1 || n < 1 || n > MAX_STUDENTS) {
        printf("bad input\n");
        exit(1);
    }
    for (i = 0; i < n; i++) {
        if (scanf("%d", &students[i].id) != 1) exit(1);
        for (j = 0; j < MARKS; j++)
            if (scanf("%d", &students[i].marks[j]) != 1) exit(1);
        students[i].average = average(students[i].marks, MARKS);
    }
    return n;
}

void sort_students(int n)           /* bubble sort, best average first */
{
    PROF_FUNCTION(F_sort_students);
    int i, j;
    for (i = 0; i < n - 1; i++)
        for (j = 0; j < n - 1 - i; j++)
            if (students[j].average < students[j + 1].average)
                swap(&students[j], &students[j + 1]);
}

void print_students(int n)
{
    PROF_FUNCTION(F_print_students);
    int i;
    for (i = 0; i < n; i++)
        printf("%d %.2f %c\n", students[i].id, students[i].average,
               letter(students[i].average));
}

void print_summary(int n)
{
    PROF_FUNCTION(F_print_summary);
    int i, count[256] = {0};
    for (i = 0; i < n; i++)
        count[(int)letter(students[i].average)]++;
    printf("A=%d B=%d C=%d D=%d F=%d\n",
           count['A'], count['B'], count['C'], count['D'], count['F']);
    printf("marks of the first student: average %.2f\n",
           average(students[0].marks, MARKS));
}

int main(void)
{
    PROF_FUNCTION(F_main);
    int n = read_students();
    sort_students(n);
    print_students(n);
    print_summary(n);
    return 0;
}
