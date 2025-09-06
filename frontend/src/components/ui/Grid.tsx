import React, { HTMLAttributes } from 'react';
import './Grid.module.css';

export type GridColumns = 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12;
export type GridGap = 'none' | 'xs' | 'sm' | 'md' | 'lg' | 'xl';
export type GridAlign = 'start' | 'center' | 'end' | 'stretch';
export type GridJustify = 'start' | 'center' | 'end' | 'between' | 'around' | 'evenly';

export interface GridProps extends HTMLAttributes<HTMLDivElement> {
  columns?: GridColumns | 'auto-fit' | 'auto-fill';
  gap?: GridGap;
  alignItems?: GridAlign;
  justifyContent?: GridJustify;
  minWidth?: string;
  as?: 'div' | 'section' | 'article' | 'main' | 'aside';
}

export function Grid({
  children,
  columns = 'auto-fit',
  gap = 'md',
  alignItems = 'stretch',
  justifyContent = 'start',
  minWidth = '280px',
  as = 'div',
  className = '',
  style = {},
  ...props
}: GridProps) {
  const Element = as;

  const gridClasses = [
    'grid',
    `grid--gap-${gap}`,
    `grid--align-${alignItems}`,
    `grid--justify-${justifyContent}`,
    className
  ].filter(Boolean).join(' ');

  const gridStyle: React.CSSProperties = {
    ...style,
    ...(minWidth && typeof columns !== 'number' && { '--grid-min-width': minWidth })
  };

  return (
    <Element className={gridClasses} style={gridStyle} {...props}>
      {children}
    </Element>
  );
}

export interface GridItemProps extends HTMLAttributes<HTMLDivElement> {
  colSpan?: GridColumns;
  rowSpan?: number;
  colStart?: GridColumns;
  rowStart?: number;
  alignSelf?: GridAlign;
  justifySelf?: GridAlign;
  as?: 'div' | 'section' | 'article' | 'header' | 'footer' | 'aside';
}

export function GridItem({
  children,
  colSpan,
  rowSpan,
  colStart,
  rowStart,
  alignSelf,
  justifySelf,
  as = 'div',
  className = '',
  style = {},
  ...props
}: GridItemProps) {
  const Element = as;

  const gridItemClasses = [
    'grid-item',
    alignSelf && `grid-item--align-${alignSelf}`,
    justifySelf && `grid-item--justify-${justifySelf}`,
    className
  ].filter(Boolean).join(' ');

  const gridItemStyle: React.CSSProperties = {
    ...style,
    ...(colSpan && { '--grid-col-span': colSpan }),
    ...(rowSpan && { '--grid-row-span': rowSpan }),
    ...(colStart && { '--grid-col-start': colStart }),
    ...(rowStart && { '--grid-row-start': rowStart })
  };

  return (
    <Element className={gridItemClasses} style={gridItemStyle} {...props}>
      {children}
    </Element>
  );
}

Grid.Item = GridItem;