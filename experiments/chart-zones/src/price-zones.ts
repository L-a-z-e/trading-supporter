import type {
  IPrimitivePaneRenderer,
  IPrimitivePaneView,
  ISeriesPrimitive,
  PrimitiveHoveredItem,
  SeriesAttachedParameter,
  Time,
} from "lightweight-charts";

// 띠 하나. 픽셀이 아니라 가격과 날짜로 적는다.
export interface PriceZone {
  id: string;
  label: string;
  top: number;
  bottom: number;
  from: Time; // 이 날짜부터 차트의 오른쪽 끝까지 칠한다
  color: string;
}

// 지금 화면에서 띠가 놓일 픽셀 위치
interface ZoneBox {
  zone: PriceZone;
  left: number;
  top: number;
  bottom: number;
}

// 캔들 시리즈에 붙어 띠를 그린다. 메서드는 모두 Lightweight Charts가 부른다.
export class PriceZones implements ISeriesPrimitive<Time> {
  private readonly zones: PriceZone[];
  private attachedTo: SeriesAttachedParameter<Time> | null = null;
  private boxes: ZoneBox[] = [];
  private readonly views: IPrimitivePaneView[];

  constructor(zones: PriceZone[]) {
    this.zones = zones;

    const renderer: IPrimitivePaneRenderer = {
      draw: (target) => {
        target.useMediaCoordinateSpace(({ context, mediaSize }) => {
          for (const box of this.boxes) {
            context.fillStyle = box.zone.color;
            context.fillRect(box.left, box.top, mediaSize.width - box.left, box.bottom - box.top);
          }
        });
      },
    };
    // "bottom"은 캔들보다 뒤에 칠한다.
    this.views = [{ zOrder: () => "bottom", renderer: () => renderer }];
  }

  attached(param: SeriesAttachedParameter<Time>): void {
    this.attachedTo = param;
    param.requestUpdate();
  }

  detached(): void {
    this.attachedTo = null;
    this.boxes = [];
  }

  // 차트가 움직이거나 크기가 바뀌면 불린다. 가격과 날짜를 픽셀로 다시 바꾼다.
  updateAllViews(): void {
    this.boxes = [];
    if (this.attachedTo === null) return;
    const { chart, series } = this.attachedTo;

    for (const zone of this.zones) {
      const left = chart.timeScale().timeToCoordinate(zone.from);
      const top = series.priceToCoordinate(zone.top);
      const bottom = series.priceToCoordinate(zone.bottom);
      if (left === null || top === null || bottom === null) continue;
      this.boxes.push({ zone, left, top, bottom });
    }
  }

  paneViews(): readonly IPrimitivePaneView[] {
    return this.views;
  }

  // 마우스가 띠 위에 있으면 그 띠의 id를 알려 준다. 클릭 이벤트에 이 id가 담긴다.
  hitTest(x: number, y: number): PrimitiveHoveredItem | null {
    const hit = this.boxes.find((box) => x >= box.left && y >= box.top && y <= box.bottom);
    if (hit === undefined) return null;
    return { externalId: hit.zone.id, zOrder: "bottom", cursorStyle: "pointer" };
  }
}
