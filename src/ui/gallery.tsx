/** Test page for the ready-to-use components. Not loaded on the website. */
import { createRoot } from "react-dom/client"
import { MotionConfig } from "motion/react"
import { ArrowRight } from "lucide-react"

import { HoverEffect } from "@/components/aceternity/card-hover-effect"
import CountUp from "@/components/reactbits/CountUp"
import SpotlightCard from "@/components/reactbits/SpotlightCard"
import { BorderBeam } from "@/components/magicui/border-beam"
import { Marquee } from "@/components/magicui/marquee"
import { ShineBorder } from "@/components/magicui/shine-border"
import { Accordion, AccordionContent, AccordionItem, AccordionTrigger } from "@/components/ui/accordion"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { NativeSelect, NativeSelectOption } from "@/components/ui/native-select"
import { Textarea } from "@/components/ui/textarea"

const areas = ["Brent", "Harrow", "Ealing", "Barnet", "Camden"]

function Block({ name, children }: { name: string; children: React.ReactNode }) {
  return (
    <section className="min-w-0" data-block={name}>
      <h2 className="mb-3 font-heading text-lg font-semibold">{name}</h2>
      {children}
    </section>
  )
}

function Gallery() {
  return (
    <div className="mx-auto grid max-w-5xl gap-10 px-5 py-10 md:grid-cols-2">
      <Block name="shadcn/ui: button">
        <div className="flex flex-wrap gap-3">
          <Button size="lg">Get a free quote <ArrowRight aria-hidden /></Button>
          <Button size="lg" variant="outline">See our work</Button>
        </div>
      </Block>
      <Block name="React Bits: CountUp">
        <p className="font-heading text-5xl font-semibold"><CountUp to={12} duration={1.5} /> months</p>
      </Block>
      <Block name="shadcn/ui: form fields">
        <form className="grid gap-4" onSubmit={(e) => e.preventDefault()}>
          <div className="grid gap-2"><Label htmlFor="g-name">Name</Label><Input id="g-name" autoComplete="name" /></div>
          <div className="grid gap-2">
            <Label htmlFor="g-need">What do you need?</Label>
            <NativeSelect id="g-need">
              <NativeSelectOption>Roofing</NativeSelectOption>
              <NativeSelectOption>Loft conversion</NativeSelectOption>
            </NativeSelect>
          </div>
          <div className="grid gap-2"><Label htmlFor="g-msg">Tell us about your project</Label><Textarea id="g-msg" /></div>
        </form>
      </Block>
      <Block name="shadcn/ui: accordion">
        <Accordion type="single" collapsible>
          <AccordionItem value="a">
            <AccordionTrigger>Do you give fixed prices?</AccordionTrigger>
            <AccordionContent>Yes. After a free visit we give you a written, itemised price.</AccordionContent>
          </AccordionItem>
        </Accordion>
      </Block>
      <Block name="React Bits: SpotlightCard">
        <SpotlightCard theme="light" spotlightColor="#f5b21b" intensity={0.6}>
          <h3 className="font-heading text-xl font-semibold">Loft conversions</h3>
          <p className="mt-2 text-muted-foreground">From £30,000</p>
        </SpotlightCard>
      </Block>
      <Block name="Magic UI: BorderBeam and ShineBorder">
        <div className="grid grid-cols-2 gap-4">
          <div className="relative rounded-lg border p-6">Border beam<BorderBeam colorFrom="#f5b21b" colorTo="#1e5485" borderWidth={2} /></div>
          <div className="relative rounded-lg border p-6">Shine border<ShineBorder shineColor={["#f5b21b", "#1e5485"]} borderWidth={2} /></div>
        </div>
      </Block>
      <div className="min-w-0 md:col-span-2">
        <Block name="Magic UI: Marquee">
          <Marquee pauseOnHover>{areas.map((a) => <span key={a} className="rounded-md bg-secondary px-5 py-2">{a}</span>)}</Marquee>
        </Block>
      </div>
      <div className="min-w-0 md:col-span-2">
        <Block name="Aceternity UI: card hover effect">
          <HoverEffect className="py-0" items={[
            { title: "House extensions", description: "From £40,000", link: "https://arkivongroup.co.uk/services/house-extensions/" },
            { title: "Loft conversions", description: "From £30,000", link: "https://arkivongroup.co.uk/services/loft-conversions/" },
            { title: "Bathrooms", description: "From £6,000", link: "https://arkivongroup.co.uk/services/bathroom-renovations/" },
          ]} />
        </Block>
      </div>
    </div>
  )
}

createRoot(document.getElementById("gallery")!).render(
  <MotionConfig reducedMotion="user"><Gallery /></MotionConfig>
)
